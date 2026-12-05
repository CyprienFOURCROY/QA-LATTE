from typing import List, Tuple, Union
import os

import openai
from dotenv import load_dotenv

from utilities.utils import get_text_after_last_think_tag


load_dotenv()

# OpenAI models (gpt-*) use API_KEY. Open models listed as MODEL_* in .env
# (e.g. MODEL_QWEN_9B=Qwen/Qwen3.5-9B) go through Hugging Face Inference
# Providers, an OpenAI-compatible endpoint: base_url=HF_BASE_URL,
# api_key=HF_TOKEN.
OPENAI_PROVIDER = openai.OpenAI(
    api_key=os.getenv("API_KEY"),
    base_url=os.getenv("API_BASE_URL") or None,
)
ERROR_LLM_PROVIDER = MAIN_LLM_PROVIDER = OPENAI_PROVIDER

# Qwen3.5 thinks before answering by default, and the thinking counts against
# max_tokens. Thinking can only be switched off with reasoning_effort="none",
# and only on some providers (tested 2026-11-26: parasail and deepinfra honour
# it; primeintellect and the router's automatic choice ignore it;
# chat_template_kwargs enable_thinking=False and "/no_think" are ignored
# everywhere). Pin the provider with hf_provider ("<model>:<provider>").
# Default = the whole 262,144-token context of Qwen3.5-9B on HF; providers
# (tested: parasail) accept it and clamp it to what the prompt leaves free.
HF_MAX_TOKENS = int(os.getenv("HF_MAX_TOKENS", "262144"))
_HF_PROVIDER = None


def hf_models() -> dict[str, str]:
    """MODEL_* entries of .env: {"MODEL_QWEN_9B": "Qwen/Qwen3.5-9B", ...}."""
    return {k: v for k, v in os.environ.items() if k.startswith("MODEL_") and v}


def resolve_model(name: str) -> str:
    """Accept either a model id or the name of its MODEL_* variable."""
    return hf_models().get(name, name)


def is_hf_model(model: str) -> bool:
    return model in hf_models().values() or "/" in model


# Mistral AI models (e.g. mistral-small-2603 = Mistral Small 4) go to Mistral's
# own OpenAI-compatible API with MISTRAL_AI_API_KEY, with the same request as
# open models (max_tokens, temperature, reasoning_effort="none" for thinking off).
MISTRAL_PREFIXES = ("mistral-", "magistral-", "ministral-", "codestral-", "devstral-")
MISTRAL_BASE_URL = "https://api.mistral.ai/v1"
_MISTRAL_PROVIDER = None


def is_mistral_model(model: str) -> bool:
    return model.startswith(MISTRAL_PREFIXES)


def is_open_model(model: str) -> bool:
    """Models sent the open-model request (Hugging Face or Mistral API)."""
    return is_hf_model(model) or is_mistral_model(model)


def provider_for(model: str) -> openai.OpenAI:
    global _HF_PROVIDER, _MISTRAL_PROVIDER
    if is_mistral_model(model):
        if _MISTRAL_PROVIDER is None:
            key = os.getenv("MISTRAL_AI_API_KEY")
            if not key:
                raise RuntimeError("MISTRAL_AI_API_KEY must be set in .env")
            _MISTRAL_PROVIDER = openai.OpenAI(
                api_key=key,
                base_url=MISTRAL_BASE_URL,
                timeout=float(os.getenv("HF_TIMEOUT", "7200")),
                max_retries=int(os.getenv("HF_MAX_RETRIES", "2")),
            )
        return _MISTRAL_PROVIDER
    if not is_hf_model(model):
        return OPENAI_PROVIDER
    if _HF_PROVIDER is None:
        token, base_url = os.getenv("HF_TOKEN"), os.getenv("HF_BASE_URL")
        if not token or not base_url:
            raise RuntimeError("HF_TOKEN and HF_BASE_URL must be set in .env")
        # A long thinking pass (up to ~200k tokens) can take well over the
        # client's default 600 s before the non-streamed reply arrives.
        _HF_PROVIDER = openai.OpenAI(
            api_key=token,
            base_url=base_url,
            timeout=float(os.getenv("HF_TIMEOUT", "7200")),
            max_retries=int(os.getenv("HF_MAX_RETRIES", "2")),  # dropped connections are retried
        )
    return _HF_PROVIDER

MAIN_LLM = os.getenv("MAIN_LLM", "gpt-5")
ERROR_LLM = os.getenv("ERROR_LLM", MAIN_LLM)


def clean_code(raw_code: str) -> str:
    """
    Extract pure Python code from an LLM response.
    """

    raw_code = get_text_after_last_think_tag(raw_code).strip()

    if "```python" in raw_code:
        return (
            raw_code
            .split("```python", 1)[1]
            .split("```", 1)[0]
            .strip()
        )

    if "```" in raw_code:
        return raw_code.split("```", 1)[0].strip()

    return raw_code


def get_pandas_code(
    dataset_name: str,
    question: str,
    schema: str,
    temperature: float = 0,
    error_code: Union[
        Tuple[str, str],
        List[Tuple[str, str]],
        None
    ] = None,
    model: Union[str, None] = None,
    thinking: Union[bool, None] = None,
    max_tokens: Union[int, None] = None,
    hf_provider: Union[str, None] = None,
) -> str:
    """thinking/max_tokens/hf_provider apply to Hugging Face models only.
    thinking=None leaves the model's default (Qwen3.5: thinking on)."""

    instructions = """
You are a pandas expert.

You must generate executable Python code for the QA-LATTE benchmark.

Rules:

- Return ONLY Python code.
- Do NOT return markdown.
- Do NOT return explanations.
- Do NOT print anything.
- Do NOT use display().
- Do NOT use input().
- Do NOT read any files.
- Do NOT use pd.read_csv().
- Do NOT use pd.read_parquet().
- Do NOT use pd.read_stata().
- The code runs with pandas 2.3.3 and numpy 2.3.3.
- Use pandas and numpy only, imported at the top of the code as:

import pandas as pd
import numpy as np

The generated code MUST start with these two import lines and MUST define:

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    ...

The function receives all tables through the dictionary 'tables'.

Example:

df_portad = tables["ii_portad"]
df_in = tables["ii_in"]

The function MUST return a pandas DataFrame.

If the answer is scalar, wrap it inside a one-row DataFrame.

Example:

return pd.DataFrame(
    {"average_age": [avg_age]}
)

Use ONLY columns present in the schema.
Use ONLY tables present in the schema.
"""

    if error_code is None:

        user_prompt = f"""
Dataset:
{dataset_name}

Schema:
{schema}

Question:
{question}

Instructions:
{instructions}
"""

    else:

        if isinstance(error_code, tuple):
            previous_attempts = [error_code]
        else:
            previous_attempts = error_code

        last_code, last_error = previous_attempts[-1]

        user_prompt = f"""
The previous code failed.

Dataset:
{dataset_name}

Schema:
{schema}

Question:
{question}

Instructions:
{instructions}

Failed code:

{last_code}

Error:

{last_error}

Please generate corrected code.
"""

        if len(previous_attempts) > 1:

            user_prompt += "\n\nEarlier failures:\n"

            for i, (code, error) in enumerate(
                previous_attempts[:-1],
                start=1,
            ):
                user_prompt += f"""

Attempt {i}

Code:

{code}

Error:

{error}

"""

    current_model = resolve_model(model or (
        ERROR_LLM
        if error_code
        else MAIN_LLM
    ))
    current_provider = provider_for(current_model)

    request = {
        "model": current_model,
        "messages": [
            {
            "role": "user",
            "content": user_prompt,
            }
        ],
    }

    if is_open_model(current_model):
        if hf_provider and is_hf_model(current_model):
            request["model"] = f"{current_model}:{hf_provider}"
        request["max_tokens"] = max_tokens or HF_MAX_TOKENS
        request["temperature"] = temperature
        if thinking is False:
            request["extra_body"] = {"reasoning_effort": "none"}
    else:
        request["max_completion_tokens"] = 5000
        # GPT-5 only accepts default temperature
        if not current_model.startswith("gpt-5"):
            request["temperature"] = temperature

    response = current_provider.chat.completions.create(
        **request
    )

    choice = response.choices[0]
    raw_code = choice.message.content or ""

    if thinking is False and is_open_model(current_model):
        details = response.usage.completion_tokens_details if response.usage else None
        if details and details.reasoning_tokens:
            raise RuntimeError(
                f"thinking was requested off but {request['model']} spent "
                f"{details.reasoning_tokens} reasoning tokens: this provider ignores reasoning_effort=none"
            )

    if not raw_code.strip():
        raise RuntimeError(
            f"{current_model} returned no code (finish_reason={choice.finish_reason}, "
            f"completion_tokens={response.usage.completion_tokens if response.usage else '?'})"
        )

    return clean_code(raw_code)