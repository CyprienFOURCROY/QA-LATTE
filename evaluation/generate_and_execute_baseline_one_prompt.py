"""One-prompt baseline (src/model/baseline_one_prompt_semeval8_itunlp/):
the model is asked once per query, its code is run once, and a crash is
final (no repair). Labels: BASELINE_ONE_PROMPT_<MODEL>.

    python3 evaluation/generate_and_execute_baseline_one_prompt.py --version 3 --model Qwen/Qwen3.5-9B
"""

import sys
from pathlib import Path

from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parent))
import semeval_harness as harness  # noqa: E402

sys.path.insert(0, str(harness.ROOT / "src" / "model" / "baseline_one_prompt_semeval8_itunlp"))
from one_prompt_agent import HF_MAX_TOKENS, get_pandas_code, is_hf_model, is_mistral_model, resolve_model  # noqa: E402

LABEL_PREFIX = "BASELINE_ONE_PROMPT_"


def model_label(model: str, thinking: bool | None = None) -> str:
    return harness.model_label(LABEL_PREFIX, resolve_model(model), thinking)


def main(args) -> None:
    load_dotenv()
    model = resolve_model(args.model)
    thinking = None if args.thinking is None else args.thinking == "on"
    label = model_label(model, thinking)

    def solve(question, source_dataset, schema, tables, script_file, log):
        code = harness.ensure_imports(get_pandas_code(
            dataset_name=source_dataset,
            question=question,
            schema=schema,
            model=model,
            temperature=0,
            thinking=thinking,
            max_tokens=args.max_tokens,
            hf_provider=args.hf_provider,
        ))
        script_file.write_text(code, encoding="utf-8")
        return harness.execute_generated_code(code, tables)

    header = [f"Model: {model}  (label: {label})", "Agent: one prompt, no repair"]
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
    main(harness.build_parser(__doc__.splitlines()[0], LABEL_PREFIX).parse_args())
