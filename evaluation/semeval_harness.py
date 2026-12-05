"""Shared harness of the two SemEval-8 ITUNLP runners:

- generate_and_execute_baseline_one_prompt.py: one prompt, the code is run
  once (labels BASELINE_ONE_PROMPT_<MODEL>);
- generate_and_execute_semeval.py: the agent with its error-repair loop
  (--max-retries, default 2; labels SEMEVAL8_<MODEL>).

Both give the agent the same schema text and run its code the same way; only
how the code is obtained differs (the `solve` function passed to `run`).
"""

import argparse
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Callable

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.pipeline.data_paths import dataset_dir  # noqa: E402  (data folder per version)


# ==================================================
# PATHS
# ==================================================

ROOT = Path(__file__).resolve().parents[1]

RAW_DATA_ROOT = ROOT / "raw_data"
PROCESSED_ROOT = ROOT / "processed"
EVAL_ROOT = ROOT / "evaluation"
SOURCE_DATASET = "hh09dta_b2"

# Written as the prediction file's entire content when code generation or
# execution fails, instead of leaving no prediction file at all -- a missing
# file makes compare_answers.py silently skip the query (never counted
# either way), which hides real failures from accuracy. compare_answers.py
# recognizes this exact sentinel and auto-classifies it "no" / "code failed"
# without spending a judge call on it.
CODE_FAILED_MARKER = "thecodefailed"


def get_csv_path(version: int) -> Path:
    return PROCESSED_ROOT / f"dataset_query_v{version}.csv"


def get_script_root(version: int, label: str) -> Path:
    return EVAL_ROOT / "saved_python_script" / "SQL_TYPE_ALONE" / f"v{version}" / label / SOURCE_DATASET


def get_pred_root(version: int, label: str) -> Path:
    return EVAL_ROOT / "predicted_answers" / "SQL_TYPE_ALONE" / f"v{version}" / label / SOURCE_DATASET


def shown(path: Path) -> Path:
    """Path for the log: relative to the repo when inside it."""
    return path.relative_to(ROOT) if path.is_relative_to(ROOT) else path


def script_path(query_name: str, version: int, label: str) -> Path:
    return get_script_root(version, label) / f"{query_name}.py"


def prediction_path(query_name: str, version: int, label: str) -> Path:
    return get_pred_root(version, label) / f"df_{query_name}.csv"


# ==================================================
# LABELS
# ==================================================

# Output folder label per LLM (--model is what is sent to the API). Keeps runs
# from different models from overwriting each other; compare_answers.py and
# compute_metrics.py take the same label as --model-name.
MODEL_NAMES = {
    "gpt-5": "GPT_5",
    "gpt-4.1": "GPT_4.1",
    "gpt-4.1-nano": "NANO",
}


def model_label(prefix: str, model: str, thinking: bool | None = None) -> str:
    """prefix + model name: ("SEMEVAL8_", "gpt-5") -> SEMEVAL8_GPT_5;
    Qwen/Qwen3.5-9B -> <prefix>QWEN3.5_9B, plus _THINK / _NOTHINK when
    thinking is given (open models only). `model` is an id, not a MODEL_* name."""
    if model in MODEL_NAMES:
        return prefix + MODEL_NAMES[model]
    label = prefix + model.split("/")[-1].upper().replace("-", "_")
    if thinking is not None:
        label += "_THINK" if thinking else "_NOTHINK"
    return label


# ==================================================
# SCHEMA, TABLES, EXECUTION
# ==================================================

def parse_json_list(value):
    if isinstance(value, list):
        return value
    return json.loads(value)


def query_name_from_script(script_path_value: str) -> str:
    return Path(script_path_value).stem


def load_tables(source_dataset: str, table_names: list[str], version: int | None = None) -> dict[str, pd.DataFrame]:
    data_dir = dataset_dir(source_dataset, version)
    tables = {}
    for table in table_names:
        path = data_dir / f"{table}.dta"
        if not path.exists():
            raise FileNotFoundError(f"Missing table file: {path}")
        tables[table] = pd.read_stata(path)
    return tables


def load_metadata_text(source_dataset: str, text_files: list[str], version: int | None = None) -> str:
    json_dir = dataset_dir(source_dataset, version) / "codebook_json"
    parts = []
    for file in text_files:
        path = json_dir / file
        if not path.exists():
            raise FileNotFoundError(f"Missing metadata text file: {path}")
        parts.append(f"TEXT FILE: {file}\n{path.read_text(encoding='utf-8')}")
    return "\n\n".join(parts)


def build_schema_text(source_dataset: str, table_names: list[str], text_files: list[str],
                      version: int | None = None) -> str:
    data_dir = dataset_dir(source_dataset, version)
    sections = []
    for table in table_names:
        path = data_dir / f"{table}.dta"
        if not path.exists():
            raise FileNotFoundError(f"Missing table file: {path}")
        df = pd.read_stata(path)
        sections.append(
            f"""
TABLE: {table}

N_ROWS: {len(df)}

COLUMNS:
{list(df.columns)}

DTYPES:
{df.dtypes.astype(str).to_dict()}

SAMPLE:
{df.head(3).to_dict(orient="records")}
""".strip()
        )
    metadata = load_metadata_text(source_dataset=source_dataset, text_files=text_files, version=version)
    return "\n\n".join(sections) + "\n\nCOLUMN METADATA\n===============\n\n" + metadata


REQUIRED_IMPORTS = ["import pandas as pd", "import numpy as np"]


def ensure_imports(code: str) -> str:
    """Make sure the agent's code imports pandas as pd and numpy as np.

    The prompt asks for both, but a model that forgets one (e.g. uses
    pd.DataFrame without importing pandas) would otherwise fail with a
    NameError that has nothing to do with answering the question.
    """
    lines = code.splitlines()
    missing = [imp for imp in REQUIRED_IMPORTS if imp not in (line.strip() for line in lines)]
    if not missing:
        return code
    return "\n".join(missing) + "\n\n" + code


def execute_generated_code(code: str, tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    namespace = {}

    # Weaker models (e.g. gpt-4.1-nano) frequently write
    # def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # as the signature but put "import pandas as pd" *inside* the function
    # body. Annotations are evaluated at def-time, before the body runs, so
    # that always raises NameError: name 'pd' is not defined -- even though
    # the function body itself would work fine once called. Deferring
    # annotation evaluation (PEP 563) sidesteps this generically, without
    # needing to know the model's exact mistake.
    exec("from __future__ import annotations\n" + code, namespace)

    if "run_query" not in namespace:
        raise RuntimeError("Generated code does not define run_query(tables).")

    result = namespace["run_query"](tables)

    if not isinstance(result, pd.DataFrame):
        raise RuntimeError(f"run_query(tables) must return a pandas DataFrame, got {type(result)}")

    return result


# ==================================================
# CLI AND QUERY LOOP
# ==================================================

DEFAULT_MODEL = "gpt-5"


def build_parser(description: str, label_prefix: str) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--version", type=int, default=3, help="benchmark version (selects the vN folders)")
    parser.add_argument(
        "--model",
        type=str,
        default=DEFAULT_MODEL,
        help=(
            "LLM: an OpenAI model (gpt-5, gpt-4.1), a Mistral API model (mistral-small-2603, key "
            "MISTRAL_AI_API_KEY) or a Hugging Face model id / MODEL_* "
            f"name from .env (e.g. MODEL_QWEN_9B). Output label: {label_prefix}<model name>."
        ),
    )
    parser.add_argument(
        "--queries",
        type=str,
        nargs="+",
        default=None,
        help="Only (re)run these query names (e.g. query_000013 query_000014), even if a prediction exists.",
    )
    parser.add_argument("--force", action="store_true", help="Reprocess every row, ignoring existing predictions.")
    parser.add_argument(
        "--thinking",
        choices=["on", "off"],
        default=None,
        help="Hugging Face and Mistral API models only: switch thinking on/off (off sends reasoning_effort=none; on Hugging Face it needs a provider that honours it, e.g. parasail). Adds _THINK/_NOTHINK to the label.",
    )
    parser.add_argument("--max-tokens", type=int, default=None, help="Hugging Face and Mistral API models only: max_tokens (thinking + answer). Default HF_MAX_TOKENS.")
    parser.add_argument("--hf-provider", type=str, default=None, help="Hugging Face models only: pin the inference provider (e.g. parasail).")
    parser.add_argument("--workers", type=int, default=1, help="Queries sent in parallel (each its own API request).")
    return parser


# solve(question, source_dataset, schema, tables, script_file, log) -> answer table.
# It writes the code it ran to script_file and may append lines to log.
Solve = Callable[[str, str, str, dict, Path, list], pd.DataFrame]


def run(
    label: str,
    solve: Solve,
    version: int,
    queries: list[str] | None = None,
    force: bool = False,
    workers: int = 1,
    header: list[str] | None = None,
) -> None:
    csv_path = get_csv_path(version)
    if not csv_path.exists():
        raise FileNotFoundError(f"Missing CSV file: {csv_path}")
    get_script_root(version, label).mkdir(parents=True, exist_ok=True)
    get_pred_root(version, label).mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(csv_path)
    query_filter = set(queries) if queries else None

    print(f"Version: {version}")
    for line in header or []:
        print(line)
    print(f"Rows in CSV: {len(df)}")
    if query_filter:
        print(f"Restricted to: {sorted(query_filter)} (always (re)run, ignoring existing predictions)")
    elif force:
        print("Force mode: reprocessing every row, ignoring existing predictions")
    else:
        print("Default mode: only rows without an existing prediction file are processed")
    print(f"Saving scripts to: {get_script_root(version, label)}")
    print(f"Saving predictions to: {get_pred_root(version, label)}")

    todo = []
    n_skipped = 0
    for idx, row in df.iterrows():
        query_name = query_name_from_script(row["python_script_path"])
        if query_filter is not None:
            if query_name not in query_filter:
                continue
        elif not force and prediction_path(query_name, version, label).exists():
            n_skipped += 1
            continue
        todo.append((idx, row))

    def process(idx, row) -> str:
        """Run one query; return its log (printed in one piece, so parallel
        queries do not interleave)."""
        query_name = query_name_from_script(row["python_script_path"])
        log = ["=" * 80, f"ROW {idx}", f"Query: {query_name}"]
        started = time.monotonic()
        pred_path = prediction_path(query_name, version, label)

        try:
            source_dataset = row["source_dataset"]
            table_names = parse_json_list(row["tables"])
            log.append(f"Tables: {table_names}")
            schema = build_schema_text(source_dataset, table_names, parse_json_list(row["text"]), version)
            tables = load_tables(source_dataset, table_names, version)
            script_file = script_path(query_name, version, label)

            pred_df = solve(row["question"], source_dataset, schema, tables, script_file, log)
            pred_df.to_csv(pred_path, index=False)

            log.append(f"Saved script: {shown(script_file)}")
            log.append(f"Saved prediction: {shown(pred_path)}")
            log.append("Status: success")

        except Exception as e:
            log.append("Status: failed")
            log.append(f"{type(e).__name__} : {e}")
            pred_path.write_text(f"{CODE_FAILED_MARKER}\nexplanation_text: {type(e).__name__}: {e}\n", encoding="utf-8")
            log.append(f"Saved failure marker: {shown(pred_path)}")

        log.append(f"Elapsed: {time.monotonic() - started:.0f} s")
        return "\n".join(log)

    print(f"Queries to run: {len(todo)} ({workers} in parallel)")
    if workers <= 1:
        for idx, row in todo:
            print(process(idx, row), flush=True)
    else:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = [pool.submit(process, idx, row) for idx, row in todo]
            for future in as_completed(futures):
                print(future.result(), flush=True)

    print("=" * 80)
    if n_skipped:
        print(f"Skipped (already had a prediction): {n_skipped}")
