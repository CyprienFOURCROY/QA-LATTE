"""LOOP_ERROR_ITUNLP agent (src/model/LOOP_ERROR_ITUNLP/): the one-prompt
ITUNLP baseline plus ITUNLP's error-feedback loop. When the code fails to
run, the model gets the failed code and the error (plus earlier failed
attempts) and writes new code; --max-retries repairs (default 2, as the
agent's main.py), so at most 3 tries. Labels: LOOP_ERROR_ITUNLP_<MODEL>
(LOOP_ERROR_ITUNLP_<MODEL>_RETRIES<N> for another --max-retries).

    python3 evaluation/generate_and_execute_loop_error_itunlp.py --version 3 --model meta-llama/Llama-3.1-8B-Instruct
"""

import sys
from pathlib import Path

from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parent))
import semeval_harness as harness  # noqa: E402

sys.path.insert(0, str(harness.ROOT / "src" / "model" / "LOOP_ERROR_ITUNLP"))
from loop_error_agent import (  # noqa: E402
    DEFAULT_MAX_RETRIES,
    HF_MAX_TOKENS,
    get_pandas_code,
    is_hf_model,
    is_mistral_model,
    resolve_model,
    solve_with_repairs,
)

LABEL_PREFIX = "LOOP_ERROR_ITUNLP_"


def model_label(model: str, thinking: bool | None = None, max_retries: int = DEFAULT_MAX_RETRIES) -> str:
    label = harness.model_label(LABEL_PREFIX, resolve_model(model), thinking)
    return label if max_retries == DEFAULT_MAX_RETRIES else f"{label}_RETRIES{max_retries}"


def main(args) -> None:
    load_dotenv()
    model = resolve_model(args.model)
    thinking = None if args.thinking is None else args.thinking == "on"
    label = model_label(model, thinking, args.max_retries)

    def solve(question, source_dataset, schema, tables, script_file, log):
        def generate(failed):
            return harness.ensure_imports(get_pandas_code(
                dataset_name=source_dataset,
                question=question,
                schema=schema,
                model=model,
                failed=failed,
                temperature=0,
                thinking=thinking,
                max_tokens=args.max_tokens,
                hf_provider=args.hf_provider,
            ))
        answer, _ = solve_with_repairs(generate, lambda code: harness.execute_generated_code(code, tables),
                                       args.max_retries, script_file, log)
        return answer

    header = [f"Model: {model}  (label: {label})",
              f"Agent: LOOP_ERROR_ITUNLP (one-prompt baseline + error feedback), up to {args.max_retries} repairs"]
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
        help="Repairs after a failed execution (default 2, as the agent's main.py; 0 = the one-prompt baseline).",
    )
    main(parser.parse_args())
