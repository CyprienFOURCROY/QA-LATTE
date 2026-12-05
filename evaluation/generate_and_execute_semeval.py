"""SemEval-8 ITUNLP agent (src/model/semeval8-itunlp/) with its error-repair
loop, as in the agent's own main.py (process_question): when the code fails
to run, the model gets the failed code and the error and writes new code;
it also sees the earlier failed attempts. --max-retries repairs (default 2,
as in main.py), so at most 3 tries. Labels: SEMEVAL8_<MODEL>
(SEMEVAL8_<MODEL>_RETRIES<N> for another --max-retries).

    python3 evaluation/generate_and_execute_semeval.py --version 3 --model Qwen/Qwen3.5-9B

The one-prompt variant (no repair) is generate_and_execute_baseline_one_prompt.py.
"""

import sys
from pathlib import Path
from typing import Callable

import pandas as pd
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parent))
import semeval_harness as harness  # noqa: E402

sys.path.insert(0, str(harness.ROOT / "src" / "model" / "semeval8-itunlp"))
from utilities.agents_modified_for_QA_LATTE import (  # noqa: E402
    HF_MAX_TOKENS,
    get_pandas_code,
    is_hf_model,
    is_mistral_model,
    resolve_model,
)

LABEL_PREFIX = "SEMEVAL8_"
DEFAULT_MAX_RETRIES = 2  # main.py: run_pipeline(..., max_retries=2)


def model_label(model: str, thinking: bool | None = None, max_retries: int = DEFAULT_MAX_RETRIES) -> str:
    label = harness.model_label(LABEL_PREFIX, resolve_model(model), thinking)
    return label if max_retries == DEFAULT_MAX_RETRIES else f"{label}_RETRIES{max_retries}"


def solve_with_repairs(
    generate: Callable[[list | None], str],
    tables: dict[str, pd.DataFrame],
    max_retries: int,
    script_file: Path,
    log: list,
) -> pd.DataFrame:
    """generate(None) -> first code; generate([(code, error), ...]) -> repaired
    code (all failed attempts so far, oldest first). The code of each failed
    attempt is kept as <query>_attempt<N>.py; <query>.py is the last one."""
    failed = []
    for attempt in range(1, max_retries + 2):
        code = harness.ensure_imports(generate(failed[:] or None))
        script_file.write_text(code, encoding="utf-8")
        try:
            result = harness.execute_generated_code(code, tables)
        except Exception as e:
            error = f"{type(e).__name__}: {e}"
            log.append(f"Attempt {attempt} failed: {error}")
            script_file.with_name(f"{script_file.stem}_attempt{attempt}.py").write_text(code, encoding="utf-8")
            if attempt > max_retries:
                raise
            failed.append((code, error))
            continue
        log.append(f"Attempts: {attempt}")
        return result


def main(args) -> None:
    load_dotenv()
    model = resolve_model(args.model)
    thinking = None if args.thinking is None else args.thinking == "on"
    label = model_label(model, thinking, args.max_retries)

    def solve(question, source_dataset, schema, tables, script_file, log):
        def generate(failed_attempts):
            return get_pandas_code(
                dataset_name=source_dataset,
                question=question,
                schema=schema,
                temperature=0,
                error_code=failed_attempts,
                model=model,
                thinking=thinking,
                max_tokens=args.max_tokens,
                hf_provider=args.hf_provider,
            )
        return solve_with_repairs(generate, tables, args.max_retries, script_file, log)

    header = [f"Model: {model}  (label: {label})", f"Agent: SemEval-8 ITUNLP, up to {args.max_retries} repairs"]
    if is_hf_model(model):
        header.append(
            f"Hugging Face: provider={args.hf_provider or 'auto'}, "
            f"thinking={'default' if thinking is None else args.thinking}, "
            f"max_tokens={args.max_tokens or HF_MAX_TOKENS}"
        )
    elif is_mistral_model(model):
        header.append(
            f"Mistral API: thinking={'default' if thinking is None else args.thinking}, "
            f"max_tokens={args.max_tokens or HF_MAX_TOKENS}"
        )
    harness.run(label, solve, args.version, args.queries, args.force, args.workers, header)


if __name__ == "__main__":
    parser = harness.build_parser(__doc__.splitlines()[0], LABEL_PREFIX)
    parser.add_argument(
        "--max-retries",
        type=int,
        default=DEFAULT_MAX_RETRIES,
        help="Repairs after a failed execution (default 2, as in the agent's main.py; 0 = one prompt).",
    )
    main(parser.parse_args())
