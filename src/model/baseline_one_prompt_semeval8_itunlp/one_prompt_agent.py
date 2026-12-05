"""One-prompt baseline derived from the SemEval-8 ITUNLP agent.

Same prompt, model routing and request settings as the QA-LATTE version of
the agent (`src/model/semeval8-itunlp/utilities/agents_modified_for_QA_LATTE.py`,
first attempt), without its error-repair loop: the model is asked once and
never sees an execution error.
"""

import os
from typing import Union

import openai
from dotenv import load_dotenv


load_dotenv()

# OpenAI models (gpt-*) use API_KEY. Open models (a "/" in the id, or a
# MODEL_* name from .env, e.g. MODEL_QWEN_9B=Qwen/Qwen3.5-9B) go through an
# OpenAI-compatible endpoint: base_url=HF_BASE_URL, api_key=HF_TOKEN.
OPENAI_PROVIDER = openai.OpenAI(
    api_key=os.getenv("API_KEY"),
    base_url=os.getenv("API_BASE_URL") or None,
)

# Qwen3.5 thinks before answering by default and the thinking counts against
# max_tokens; it can only be switched off with reasoning_effort="none", on
# some providers (parasail, deepinfra). Default = Qwen3.5-9B's whole context.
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
        # A long thinking pass can take well over the client's default 600 s.
        _HF_PROVIDER = openai.OpenAI(
            api_key=token,
            base_url=base_url,
            timeout=float(os.getenv("HF_TIMEOUT", "7200")),
            max_retries=int(os.getenv("HF_MAX_RETRIES", "2")),  # dropped connections are retried
        )
    return _HF_PROVIDER


INSTRUCTIONS = """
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


def build_prompt(dataset_name: str, question: str, schema: str) -> str:
    return f"""
Dataset:
{dataset_name}

Schema:
{schema}

Question:
{question}

Instructions:
{INSTRUCTIONS}
"""


def clean_code(raw_code: str) -> str:
    """Extract pure Python code from an LLM response."""
    end_of_thinking = raw_code.rfind("</think>")
    if end_of_thinking != -1:
        raw_code = raw_code[end_of_thinking + len("</think>"):]
    raw_code = raw_code.strip()
    if "```python" in raw_code:
        return raw_code.split("```python", 1)[1].split("```", 1)[0].strip()
    if "```" in raw_code:
        return raw_code.split("```", 1)[0].strip()
    return raw_code


def get_pandas_code(
    dataset_name: str,
    question: str,
    schema: str,
    model: str,
    temperature: float = 0,
    thinking: Union[bool, None] = None,
    max_tokens: Union[int, None] = None,
    hf_provider: Union[str, None] = None,
) -> str:
    """One call to `model`; returns the Python code of its answer.
    thinking/max_tokens/hf_provider apply to open (Hugging Face) models only;
    thinking=None keeps the model's default."""
    return request_code(build_prompt(dataset_name, question, schema), model, temperature, thinking, max_tokens, hf_provider)


def request_code(
    prompt: str,
    model: str,
    temperature: float = 0,
    thinking: Union[bool, None] = None,
    max_tokens: Union[int, None] = None,
    hf_provider: Union[str, None] = None,
) -> str:
    """Send one user message to `model` and return the Python code of its
    answer (also used by LOOP_ERROR_ITUNLP for its repair prompts)."""
    model = resolve_model(model)
    request = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
    }

    if is_open_model(model):
        if hf_provider and is_hf_model(model):
            request["model"] = f"{model}:{hf_provider}"
        request["max_tokens"] = max_tokens or HF_MAX_TOKENS
        request["temperature"] = temperature
        if thinking is False:
            request["extra_body"] = {"reasoning_effort": "none"}
    else:
        request["max_completion_tokens"] = 5000
        if not model.startswith("gpt-5"):  # GPT-5 only accepts the default temperature
            request["temperature"] = temperature

    response = provider_for(model).chat.completions.create(**request)
    choice = response.choices[0]
    raw_code = choice.message.content or ""

    if thinking is False and is_open_model(model):
        details = response.usage.completion_tokens_details if response.usage else None
        if details and details.reasoning_tokens:
            raise RuntimeError(
                f"thinking was requested off but {request['model']} spent "
                f"{details.reasoning_tokens} reasoning tokens: this provider ignores reasoning_effort=none"
            )

    if not raw_code.strip():
        raise RuntimeError(
            f"{model} returned no code (finish_reason={choice.finish_reason}, "
            f"completion_tokens={response.usage.completion_tokens if response.usage else '?'})"
        )

    return clean_code(raw_code)
