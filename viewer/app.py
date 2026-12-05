"""
Local browser UI for exploring QA-LATTE benchmark queries and model runs.

Run with:
    python3 viewer/app.py

Then open http://127.0.0.1:5057
"""

import functools
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from flask import Flask, jsonify, request, send_from_directory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.pipeline.data_paths import dataset_dir  # noqa: E402  (v4 on: tables without `ls`)

RAW_DATA_ROOT = ROOT / "raw_data"
PROCESSED_ROOT = ROOT / "processed"
EVAL_ROOT = ROOT / "evaluation"
STATIC_DIR = Path(__file__).resolve().parent / "static"

# Generation runs are versioned (v1 = no structural bias, v2 = rotates a
# structural bias into each generated query plan).
KNOWN_QUESTION_TYPES = ["SQL_TYPE_ALONE"]

# Written by evaluation/semeval_harness.py as the first line of a
# prediction file when code generation/execution failed. compare_answers.py auto-
# classifies that "no" without a judge call; the analysis view distinguishes
# it from a judge-based "incorrect" since it's a different failure mode.
CODE_FAILED_MARKER = "thecodefailed"

OUTCOMES = ["correct", "incorrect", "code_failed", "judge_infra_failed"]

MAX_ANSWER_ROWS = 500
MAX_TABLE_PAGE_SIZE = 1000

app = Flask(__name__, static_folder=None)


# ==================================================
# HELPERS
# ==================================================

def get_version_arg():
    raw = request.args.get("version")
    return int(raw) if raw not in (None, "") else None


def safe_value(value, default=""):
    if value is None:
        return default
    if isinstance(value, float) and pd.isna(value):
        return default
    return value


def safe_int_value(value):
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    return int(value)


def parse_json_list(value):
    if isinstance(value, list):
        return value
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return []
    return json.loads(value)


def query_name_from_script_path(path_value: str) -> str:
    return Path(path_value).stem


def display_path(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def read_text_or_none(path: Path):
    return path.read_text(encoding="utf-8") if path.exists() else None


def read_csv_preview(path: Path, max_rows: int = MAX_ANSWER_ROWS):
    if not path.exists():
        return None

    df = pd.read_csv(path)
    truncated = len(df) > max_rows

    return {
        "columns": list(df.columns),
        "rows": json.loads(df.head(max_rows).to_json(orient="records")),
        "total_rows": int(len(df)),
        "truncated": truncated,
    }


# ---------- version-aware path resolution ----------
# saved_python_script / predicted_answers : {root}/{question_type}/v{n}/{model}/{dataset}
# explanation                             : results/explanation/{question_type}/{model}/v{n}/{dataset}
# gold_answer                             : processed/gold_answer/{question_type}/v{n}/{dataset}
# eval csv                                : results/{question_type}_{model}_{dataset}_v{n}_eval.csv
# These orderings come straight from the pipeline scripts (semeval_harness.py,
# compare_answers.py, SQL_TYPE_creating_gold_answer.py) — they are NOT uniform, so each
# helper below mirrors its producing script rather than assuming one shared convention.

def dataset_csv_path(question_type: str, version) -> Path:
    return PROCESSED_ROOT / f"dataset_query_v{version}.csv"


def available_versions(question_type: str) -> list[int]:
    pattern = re.compile(r"dataset_query_v(\d+)\.csv$")
    versions = []
    for p in PROCESSED_ROOT.glob("dataset_query_v*.csv"):
        m = pattern.match(p.name)
        if m:
            versions.append(int(m.group(1)))
    return sorted(versions)


def gold_answer_path(question_type: str, dataset: str, query_name: str, version) -> Path:
    base = PROCESSED_ROOT / "gold_answer" / question_type
    base = base / f"v{version}"
    return base / dataset / f"df_{query_name}.csv"


def saved_script_dir(question_type: str, model: str, dataset: str, version) -> Path:
    base = EVAL_ROOT / "saved_python_script" / question_type
    base = base / f"v{version}"
    return base / model / dataset


def predicted_answer_dir(question_type: str, model: str, dataset: str, version) -> Path:
    base = EVAL_ROOT / "predicted_answers" / question_type
    base = base / f"v{version}"
    return base / model / dataset


def explanation_dir_path(question_type: str, model: str, dataset: str, version) -> Path:
    base = EVAL_ROOT / "results" / "explanation" / question_type / model
    base = base / f"v{version}"
    return base / dataset


def eval_csv_path(question_type: str, model: str, dataset: str, version) -> Path:
    return EVAL_ROOT / "results" / f"{question_type}_{model}_{dataset}_v{version}_eval.csv"


# Cached readers are keyed on (path, mtime), not just path: this is a live
# view over files the pipeline scripts keep rewriting while the server stays
# up (re-running compare_answers.py, adding queries, re-checking code), so a
# plain lru_cache-by-path would keep serving a pre-edit snapshot forever.
# Stat-ing the file on every request is effectively free next to parsing it.

@functools.lru_cache(maxsize=64)
def _read_csv_cached(path: Path, mtime_ns: int) -> pd.DataFrame:
    return pd.read_csv(path)


@functools.lru_cache(maxsize=64)
def _read_stata_cached(path: Path, mtime_ns: int) -> pd.DataFrame:
    return pd.read_stata(path)


def load_dataset_csv(question_type: str, version) -> pd.DataFrame:
    csv_path = dataset_csv_path(question_type, version)
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV not found: {csv_path}")

    df = _read_csv_cached(csv_path, csv_path.stat().st_mtime_ns).copy()
    df["query_name"] = df["python_script_path"].apply(query_name_from_script_path)
    return df


def load_eval_csv(question_type: str, model: str, dataset: str, version):
    path = eval_csv_path(question_type, model, dataset, version)
    if not path.exists():
        return None
    return _read_csv_cached(path, path.stat().st_mtime_ns)


def load_raw_table(dataset: str, table: str, version=None) -> pd.DataFrame:
    path = dataset_dir(dataset, version) / f"{table}.dta"
    if not path.exists():
        raise FileNotFoundError(f"Missing table: {path}")
    return _read_stata_cached(path, path.stat().st_mtime_ns)


def eval_row_for_query(question_type: str, model: str, dataset: str, query_name: str, version):
    eval_df = load_eval_csv(question_type, model, dataset, version)
    if eval_df is None:
        return None

    matches = eval_df[eval_df["query_name"] == query_name]
    if matches.empty:
        return None

    # compare_answers.py appends a new row on every re-run rather than
    # replacing a prior "failed" attempt for the same query_name, so a
    # query retried after a transient judge failure ends up with more than
    # one row here. Always take the most recently appended one.
    r = matches.iloc[-1]
    return {
        "comparison_status": safe_value(r.get("comparison_status")),
        "answer": safe_value(r.get("answer")),
        "error_type": safe_value(r.get("error_type")),
    }


def plan_attempt_history(version, query_name: str):
    """Issue codes of every plan tried for this query (from plan_attempts.csv)."""
    path = PROCESSED_ROOT / "logs" / "SQL_TYPE_ALONE" / f"v{version}" / "plan_attempts.csv"
    match = re.search(r"query_(\d+)", query_name)
    if not path.exists() or not match:
        return None
    log = _read_csv_cached(path, path.stat().st_mtime_ns)
    rows = log[(log["query_index"] == int(match.group(1))) & (log["status"] == "accepted")]
    if rows.empty:
        return None
    return json.loads(rows.iloc[-1]["issues_per_attempt"])


# ==================================================
# API — selection
# ==================================================

@app.get("/api/config")
def api_config():
    source_datasets = sorted(
        p.name for p in RAW_DATA_ROOT.iterdir()
        if p.is_dir() and not p.name.startswith(".")
    ) if RAW_DATA_ROOT.exists() else []

    question_types = []
    for qt in KNOWN_QUESTION_TYPES:
        versions = available_versions(qt)
        if versions:
            question_types.append({"name": qt, "versioned": True, "versions": versions})

    return jsonify({
        "question_types": question_types,
        "source_datasets": source_datasets,
    })


def discover_models(question_type: str, dataset: str, version) -> list[str]:
    root = EVAL_ROOT / "saved_python_script" / question_type / f"v{version}"

    if not root.exists():
        return []

    return sorted(
        p.name for p in root.iterdir()
        if p.is_dir() and (p / dataset).exists()
    )


@app.get("/api/models")
def api_models():
    question_type = request.args["question_type"]
    dataset = request.args["dataset"]
    version = get_version_arg()
    return jsonify(discover_models(question_type, dataset, version))


# ==================================================
# API — queries
# ==================================================

@app.get("/api/queries")
def api_queries():
    question_type = request.args["question_type"]
    dataset = request.args["dataset"]
    version = get_version_arg()
    model = request.args.get("model") or None

    df = load_dataset_csv(question_type, version)
    subset = df[df["source_dataset"] == dataset]

    rows = []
    for _, row in subset.iterrows():
        query_name = row["query_name"]

        entry = {
            "query_name": query_name,
            "question": safe_value(row.get("question")),
            "plan_attempts": safe_int_value(row.get("plan_attempts")),
            "tables": parse_json_list(row["tables"]),
            "check_if_code_works": safe_value(row.get("check_if_code_works")),
            "bias": safe_value(row.get("bias")),
            "number_of_nested_queries": safe_int_value(row.get("number_of_nested_queries")),
            "eval": None,
        }

        if model:
            entry["eval"] = eval_row_for_query(question_type, model, dataset, query_name, version)

        rows.append(entry)

    rows.sort(key=lambda r: r["query_name"])
    return jsonify(rows)


@app.get("/api/query_detail")
def api_query_detail():
    question_type = request.args["question_type"]
    dataset = request.args["dataset"]
    query_name = request.args["query_name"]
    version = get_version_arg()
    model = request.args.get("model") or None

    df = load_dataset_csv(question_type, version)
    matches = df[(df["source_dataset"] == dataset) & (df["query_name"] == query_name)]
    if matches.empty:
        return jsonify({"error": "query not found"}), 404

    row = matches.iloc[0]

    gold_script_path = PROCESSED_ROOT / row["python_script_path"]
    gold_path = gold_answer_path(question_type, dataset, query_name, version)

    plan_path = PROCESSED_ROOT / safe_value(row.get("query_plan_path"))

    benchmark = {
        "question": safe_value(row.get("question")),
        "query_plan_path": display_path(plan_path) if row.get("query_plan_path") else "",
        "query_plan": read_text_or_none(plan_path) if row.get("query_plan_path") else None,
        "plan_attempts": safe_int_value(row.get("plan_attempts")),
        "attempt_history": plan_attempt_history(version, query_name),
        "tables": parse_json_list(row["tables"]),
        "text_files": parse_json_list(row["text"]),
        "check_if_code_works": safe_value(row.get("check_if_code_works")),
        "bias": safe_value(row.get("bias")),
        "number_of_nested_queries": safe_int_value(row.get("number_of_nested_queries")),
        "gold_script_path": display_path(gold_script_path),
        "gold_script": read_text_or_none(gold_script_path),
        "gold_answer": read_csv_preview(gold_path),
    }

    model_data = None
    if model:
        script_path = saved_script_dir(question_type, model, dataset, version) / f"{query_name}.py"
        pred_path = predicted_answer_dir(question_type, model, dataset, version) / f"df_{query_name}.csv"
        expl_dir = explanation_dir_path(question_type, model, dataset, version)

        model_data = {
            "model": model,
            "predicted_script": read_text_or_none(script_path),
            "predicted_answer": read_csv_preview(pred_path),
            "explanation": read_text_or_none(expl_dir / f"{query_name}_explanation.txt"),
            "raw_response": read_text_or_none(expl_dir / f"{query_name}_raw_response.txt"),
            "debug": read_text_or_none(expl_dir / f"{query_name}_debug.txt"),
            "eval": eval_row_for_query(question_type, model, dataset, query_name, version),
        }

    return jsonify({"benchmark": benchmark, "model": model_data})


# ==================================================
# API — raw tables
# ==================================================

@app.get("/api/table")
def api_table():
    dataset = request.args["dataset"]
    table = request.args["table"]
    offset = max(int(request.args.get("offset", 0)), 0)
    limit = min(int(request.args.get("limit", 200)), MAX_TABLE_PAGE_SIZE)

    try:
        df = load_raw_table(dataset, table, request.args.get("version") or None)
    except FileNotFoundError:
        return jsonify({"error": "table not found"}), 404

    chunk = df.iloc[offset: offset + limit]

    return jsonify({
        "columns": list(df.columns),
        "dtypes": {str(c): str(t) for c, t in df.dtypes.items()},
        "rows": json.loads(chunk.to_json(orient="records")),
        "total_rows": int(len(df)),
        "offset": offset,
        "limit": limit,
    })


@app.get("/api/codebook")
def api_codebook():
    dataset = request.args["dataset"]
    table = request.args["table"]
    path = dataset_dir(dataset, request.args.get("version") or None) / "codebook_json" / f"{table}_enriched.txt"
    return jsonify({"text": read_text_or_none(path)})


# ==================================================
# API — failure analysis (by bias / join width / table)
# ==================================================

def is_code_failed_pred(pred_path: Path) -> bool:
    if not pred_path.exists():
        return False
    try:
        # The marker is the first line. Newer runs append
        # "explanation_text: <ExceptionType>: <message>" below it, older ones
        # are the bare marker, so match the first line only.
        with pred_path.open(encoding="utf-8", errors="replace") as fh:
            return fh.readline().strip() == CODE_FAILED_MARKER
    except Exception:
        return False


def empty_outcome_counts() -> dict:
    return {o: 0 for o in OUTCOMES}


@app.get("/api/analysis")
def api_analysis():
    question_type = request.args["question_type"]
    dataset = request.args["dataset"]
    versions = available_versions(question_type)
    models_out = {}

    for version in versions:
        try:
            df = load_dataset_csv(question_type, version)
        except FileNotFoundError:
            continue

        subset = df[df["source_dataset"] == dataset]
        if subset.empty:
            continue

        meta_by_query = {
            row["query_name"]: {
                "bias": safe_value(row.get("bias")),
                "tables": parse_json_list(row["tables"]),
            }
            for _, row in subset.iterrows()
        }

        for model in discover_models(question_type, dataset, version):
            eval_df = load_eval_csv(question_type, model, dataset, version)
            if eval_df is None:
                continue

            overall = empty_outcome_counts()
            by_bias: dict = {}
            by_n_tables: dict = {}
            by_table: dict = {}

            for _, r in eval_df.iterrows():
                meta = meta_by_query.get(r.get("query_name"))
                if meta is None:
                    continue

                if safe_value(r.get("comparison_status")) != "success":
                    outcome = "judge_infra_failed"
                else:
                    pred_path = (
                        predicted_answer_dir(question_type, model, dataset, version)
                        / f"df_{r['query_name']}.csv"
                    )
                    if is_code_failed_pred(pred_path):
                        outcome = "code_failed"
                    else:
                        outcome = "correct" if r.get("answer") == "yes" else "incorrect"

                overall[outcome] += 1

                bias = meta["bias"]
                if bias:
                    by_bias.setdefault(bias, empty_outcome_counts())[outcome] += 1

                n_tables = str(len(meta["tables"]))
                by_n_tables.setdefault(n_tables, empty_outcome_counts())[outcome] += 1

                for t in meta["tables"]:
                    by_table.setdefault(t, empty_outcome_counts())[outcome] += 1

            key = f"{model}__v{version}"
            models_out[key] = {
                "model": model,
                "version": version,
                "total": sum(overall.values()),
                "overall": overall,
                "by_bias": by_bias,
                "by_n_tables": by_n_tables,
                "by_table": by_table,
            }

    return jsonify({
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "models": models_out,
    })


# ==================================================
# STATIC FRONTEND
# ==================================================

@app.get("/")
def index():
    return send_from_directory(STATIC_DIR, "index.html")


@app.get("/<path:filename>")
def static_files(filename):
    return send_from_directory(STATIC_DIR, filename)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5057, debug=True, use_reloader=False)
