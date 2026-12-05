"""LOOP_ERROR_ITUNLP: the one-prompt ITUNLP baseline plus the error-feedback
loop of the SemEval-8 ITUNLP agent.

- First attempt: exactly the baseline's prompt and request
  (`baseline_one_prompt_semeval8_itunlp/one_prompt_agent.py`).
- When the code fails to run, the model gets the failed code and the error
  (`<ExceptionType>: <message>`) plus the earlier failed attempts, and writes
  new code. Up to `max_retries` repairs (default 2, as `run_pipeline(...,
  max_retries=2)` in the agent's own main.py), so at most 3 tries.
- Only execution errors are sent back. An empty model answer is not repaired
  (as upstream); a wrong but running answer is final.

The repair prompt is the QA-LATTE version of ITUNLP's (latest failed code and
error, then the earlier failures), the same text as
`semeval8-itunlp/utilities/agents_modified_for_QA_LATTE.py`.
"""

import sys
from pathlib import Path
from typing import Callable, Union

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "baseline_one_prompt_semeval8_itunlp"))
from one_prompt_agent import (  # noqa: E402
    HF_MAX_TOKENS,
    INSTRUCTIONS,
    build_prompt,
    is_hf_model,
    is_mistral_model,
    request_code,
    resolve_model,
)

__all__ = ["HF_MAX_TOKENS", "DEFAULT_MAX_RETRIES", "build_repair_prompt", "get_pandas_code",
           "is_hf_model", "is_mistral_model", "resolve_model", "solve_with_repairs"]

DEFAULT_MAX_RETRIES = 2

FailedAttempts = list[tuple[str, str]]  # [(code, "<ExceptionType>: <message>"), ...], oldest first


def build_repair_prompt(dataset_name: str, question: str, schema: str, failed: FailedAttempts) -> str:
    """Prompt after a failed execution: the baseline's context, the last failed
    code and its error, then the earlier failures."""
    last_code, last_error = failed[-1]
    prompt = f"""
The previous code failed.

Dataset:
{dataset_name}

Schema:
{schema}

Question:
{question}

Instructions:
{INSTRUCTIONS}

Failed code:

{last_code}

Error:

{last_error}

Please generate corrected code.
"""
    if len(failed) > 1:
        prompt += "\n\nEarlier failures:\n"
        for i, (code, error) in enumerate(failed[:-1], start=1):
            prompt += f"""

Attempt {i}

Code:

{code}

Error:

{error}

"""
    return prompt


def get_pandas_code(
    dataset_name: str,
    question: str,
    schema: str,
    model: str,
    failed: Union[FailedAttempts, None] = None,
    temperature: float = 0,
    thinking: Union[bool, None] = None,
    max_tokens: Union[int, None] = None,
    hf_provider: Union[str, None] = None,
) -> str:
    """failed=None: the baseline's first prompt; otherwise the repair prompt."""
    prompt = (build_repair_prompt(dataset_name, question, schema, failed) if failed
              else build_prompt(dataset_name, question, schema))
    return request_code(prompt, model, temperature, thinking, max_tokens, hf_provider)


def solve_with_repairs(
    generate: Callable[[Union[FailedAttempts, None]], str],
    run_code: Callable[[str], pd.DataFrame],
    max_retries: int,
    script_file: Path,
    log: list,
) -> tuple[pd.DataFrame, int]:
    """generate(None) -> first code; generate(failed) -> repaired code.
    run_code(code) runs it (raises on error). Returns (answer, attempts used).
    <query>.py is the last code; each failed attempt is also kept as
    <query>_attempt<N>.py. The last error is re-raised when all tries fail."""
    failed: FailedAttempts = []
    for attempt in range(1, max_retries + 2):
        code = generate(failed[:] or None)
        script_file.write_text(code, encoding="utf-8")
        try:
            result = run_code(code)
        except Exception as e:
            error = f"{type(e).__name__}: {e}"
            log.append(f"Attempt {attempt} failed: {error}")
            script_file.with_name(f"{script_file.stem}_attempt{attempt}.py").write_text(code, encoding="utf-8")
            if attempt > max_retries:
                raise
            failed.append((code, error))
            continue
        log.append(f"Attempts: {attempt}")
        return result, attempt
