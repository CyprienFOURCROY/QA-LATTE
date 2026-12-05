import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))

import os
import re
import json
import random
import argparse
import logging
import time
from datetime import datetime

import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI

from src.model.QA_LATTE.QueryGeneration.SQL_TYPE_ALONE import (
    LLMClient,
    parse_llm_json_response,
    extract_query_plan,
    validate_or_repair_query_plan,
    verbalize_plan,
    load_table_metadata,
    save_query_plan,
    TableCatalog,
    PlanRepairError,
)
from src.pipeline.code_checking_utils import CSV_COLUMNS
from src.pipeline.data_paths import dataset_dir
from src.pipeline.SQL_TYPE_ALONE.versions.v4.prompt import build_query_plan_prompt
from src.pipeline.SQL_TYPE_ALONE.versions.v4.checks import count_differs_from_rows


# =====================
# VERSION
# =====================

VERSION = 4
# The model that writes and repairs the query plans of this version.
GENERATION_MODEL = "Qwen/Qwen3.6-27B"
# Wording options of verbalize_plan for this version (also applied by
# SQL_TYPE_Regenerate_Questions.py): a count of a column with coded answers
# says "with an answer recorded to "X?"" (households that answered, whatever
# the answer); models read "with a recorded "X?"" as "X is Yes".
QUESTION_OPTIONS = {"answer_counts": True}


# =====================
# CONFIG
# =====================

SOURCE_DATASET = "hh09dta_b2"

RAW_DATA_ROOT = ROOT / "raw_data"
PROCESSED_ROOT = ROOT / "processed"

# v4 reads the tables without `ls` (src/pipeline/data_paths.py).
DATA_DIR = dataset_dir(SOURCE_DATASET, VERSION)
JSON_DIR = DATA_DIR / "codebook_json"

# v4 rotates deterministically (by script index) through forcing a HAVING-style
# post-aggregation filter, a scalar_filter node, a chained multi-join across 3
# tables and a count of a column with missing values that differs from the
# number of rows (COUNT(column) vs COUNT(*); replaces v2/v3's nested
# aggregation, which was degenerate on one-row-per-household tables).
# join_fanout was dropped on 2026-12-14: every generation table has one row per
# household, so no join can multiply rows (0 of 611 gold joins did); queries
# 000001-000073 were made with the 5-bias rotation (bias column of the CSV).
BIAS_ROTATION = [
    "having",
    "scalar_filter",
    "multi_join",
    "count_column",
]

# v4 adds a column to the dataset CSV: the imposed columns, one per table
# shown to the LLM ("table.column", JSON list).
CSV_COLUMNS_V4 = CSV_COLUMNS + ["required_columns"]

# Keys never imposed (every table has them; imposing them forces nothing).
NOT_REQUIRED = {"folio", "ls"}

# Tables shown without an imposed column. ii_portad is in every query and only
# has State, Age Interviewed and "Result Interview" (an unlabeled code, 20 for
# 9,044 of 9,092 households): imposing them added nothing (user, 2026-12-14).
NOT_IMPOSED_TABLES = {"ii_portad"}

# A column is imposed only if at least this many rows have a value: nearly
# empty columns gave empty answers or filters on values that never occur
# (smoke test 2026-12-14: 2 of 5 candidates accepted). 136 of 278 columns.
MIN_RECORDED_VALUES = 500


def get_csv_path(version: int) -> Path:
    return PROCESSED_ROOT / f"dataset_query_v{version}.csv"


def get_generated_script_dir(version: int) -> Path:
    return (
        PROCESSED_ROOT
        / "python_script_for_queries"
        / "SQL_TYPE_ALONE"
        / f"v{version}"
        / SOURCE_DATASET
    )


def get_bias_for_query_index(version: int, query_index: int) -> str | None:
    if version == 1:
        return None

    # Rotates on the persistent script index (not the in-run offset), so the
    # bias rotation holds across separate CLI invocations too -- the normal
    # usage pattern is one query per run (n_queries=1).
    return BIAS_ROTATION[(query_index - 1) % len(BIAS_ROTATION)]


LOGS_ROOT = PROCESSED_ROOT / "logs" / "SQL_TYPE_ALONE"


def get_log_dir(version: int) -> Path:
    return LOGS_ROOT / f"v{version}"


ATTEMPTS_LOG_COLUMNS = [
    "timestamp",
    "query_index",
    "status",
    "n_plans",
    "issues_per_attempt",
    "bias",
    "tables",
    "seed",
    "required_columns",
]


def get_attempts_log_path(version: int) -> Path:
    """One row per generated query (accepted or not): how many plans the LLM
    needed before one passed every check, and why each rejected plan failed."""
    return get_log_dir(version) / "plan_attempts.csv"


def append_attempts_log(
    version: int,
    query_index: int,
    status: str,
    attempts: list[dict],
    bias: str | None,
    table_names: list[str],
    seed: int | None = None,
    required_columns: list[str] | None = None,
) -> None:
    path = get_attempts_log_path(version)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and list(pd.read_csv(path, nrows=0).columns) != ATTEMPTS_LOG_COLUMNS:
        # Log written before a column was added (e.g. seed): rewrite it once
        # with the current columns, old rows left empty there.
        old = pd.read_csv(path, dtype=str, keep_default_na=False)
        old.reindex(columns=ATTEMPTS_LOG_COLUMNS, fill_value="").to_csv(path, index=False)

    row = pd.DataFrame([{
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "query_index": query_index,
        "status": status,
        "n_plans": len(attempts),
        "issues_per_attempt": json.dumps([a["issues"] for a in attempts]),
        "bias": bias or "",
        "tables": json.dumps(table_names),
        "seed": "" if seed is None else seed,
        "required_columns": json.dumps(required_columns or []),
    }], columns=ATTEMPTS_LOG_COLUMNS)

    row.to_csv(path, mode="a", header=not path.exists(), index=False)


def log_attempts(logger: logging.Logger, attempts: list[dict]) -> None:
    for a in attempts:
        if a["ok"]:
            logger.info(f"  plan {a['attempt']}: accepted")
        else:
            logger.info(f"  plan {a['attempt']}: rejected {a['issues']}")


def setup_logging(version: int) -> logging.Logger:
    log_dir = get_log_dir(version)
    log_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_path = log_dir / f"generation_{timestamp}.log"

    logger = logging.getLogger(f"sql_type_generation_v{version}")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    logger.propagate = False

    formatter = logging.Formatter(
        fmt="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%H:%M:%S",
    )

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    file_handler = logging.FileHandler(log_path, encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    logger.info(f"Logging to: {log_path}")

    return logger


NATURAL_SAMPLING_DICT = {
    1: "ii_portad",
    2: {"non_detailed": "ii_su"},
    3: "ii_inr",
    4: {"non_detailed": "ii_nna"},
    5: "ii_ah",
    6: "ii_crh",
    7: "ii_in",
    8: "ii_se",
    9: "ii_vlh",
}


# =====================
# ENVIRONMENT CHECKS
# =====================

def check_environment(version: int) -> None:
    """Check the raw data, and create the output CSV and folders if missing.

    A fresh repo needs no manual setup: the first run creates
    processed/dataset_query_v{N}.csv (header only) and the script folder.
    """
    for path, what in [
        (RAW_DATA_ROOT, "Raw data root"),
        (DATA_DIR, "Dataset folder"),
        (JSON_DIR, "Codebook folder"),
        (DATA_DIR / "table_metadata.json", "Table metadata"),
    ]:
        if not path.exists():
            raise FileNotFoundError(f"{what} not found: {path}")

    csv_path = get_csv_path(version)
    generated_script_dir = get_generated_script_dir(version)

    generated_script_dir.mkdir(parents=True, exist_ok=True)

    if not csv_path.exists():
        csv_path.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(columns=CSV_COLUMNS_V4).to_csv(csv_path, index=False)

    existing_columns = list(pd.read_csv(csv_path, nrows=0).columns)

    if existing_columns != CSV_COLUMNS_V4:
        raise ValueError(
            "CSV columns are incorrect.\n"
            f"Expected: {CSV_COLUMNS_V4}\n"
            f"Found:    {existing_columns}"
        )


# =====================
# TABLE SAMPLING
# =====================

def query_seed(run_seed: int, query_index: int) -> int:
    """The seed of one query: a pure function of the run seed and the query's
    script index (string seeding is hashed with SHA-512, stable across runs)."""
    return random.Random(f"{run_seed}:{query_index}").randrange(2**32)


def draw_query_setup(
    seed: int,
    min_extra_tables: int,
    max_extra_tables: int,
) -> tuple[list[str], int]:
    """Every random choice of one query, from its seed: the extra tables
    (their number in [min, max], then which ones) and the number of nested
    queries. The same seed also fixes the prompt's random parts
    (build_query_plan_prompt(random_seed=seed)), so a stored seed rebuilds
    the exact prompt."""
    if min_extra_tables < 1:
        raise ValueError("min_extra_tables must be >= 1")

    available_numbers = list(range(2, 10))

    if max_extra_tables > len(available_numbers):
        raise ValueError(
            f"max_extra_tables must be <= {len(available_numbers)} "
            f"(only that many extra tables exist beyond ii_portad)"
        )

    if min_extra_tables > max_extra_tables:
        raise ValueError("min_extra_tables must be <= max_extra_tables")

    rng = random.Random(seed)
    n_extra_tables = rng.randint(min_extra_tables, max_extra_tables)
    subset_numbers = [1] + rng.sample(available_numbers, k=n_extra_tables)

    table_names = []
    for table_number in subset_numbers:
        value = NATURAL_SAMPLING_DICT[table_number]
        table_names.append(value["non_detailed"] if isinstance(value, dict) else value)

    number_of_nested_queries = rng.randint(1, 3)
    return table_names, number_of_nested_queries


def draw_required_columns(
    seed: int | None,
    visible: dict[str, list[str]],
    tables: dict[str, pd.DataFrame],
) -> list[str]:
    """v4: one imposed column per extra table shown to the LLM ("table.column";
    none for NOT_IMPOSED_TABLES), drawn uniformly among the columns it sees
    that have at least MIN_RECORDED_VALUES values (keys folio/ls excluded).
    Its own random stream from the query's seed: the same seed gives the same
    columns."""
    rng = random.Random(None if seed is None else f"{seed}:required_columns")
    required = []
    for table, columns in visible.items():
        if table in NOT_IMPOSED_TABLES:
            continue
        candidates = sorted(
            c for c in columns
            if c not in NOT_REQUIRED and int(tables[table][c].notna().sum()) >= MIN_RECORDED_VALUES
        )
        if candidates:
            required.append(f"{table}.{rng.choice(candidates)}")
    return required


def load_tables(table_names: list[str]) -> dict[str, pd.DataFrame]:
    tables = {}

    for table_name in table_names:
        path = DATA_DIR / f"{table_name}.dta"

        if not path.exists():
            raise FileNotFoundError(f"Missing Stata file: {path}")

        tables[table_name] = pd.read_stata(path)

    return tables


def metadata_text_name(table_name: str) -> str:
    return f"{table_name}_enriched.txt"


def load_metadata_text(table_name: str) -> str:
    path = JSON_DIR / metadata_text_name(table_name)

    if not path.exists():
        raise FileNotFoundError(f"Missing metadata text file: {path}")

    return path.read_text(encoding="utf-8")


def codebook_json_name(table_name: str) -> str:
    return f"{table_name}_enriched_with_missing_values.json"


def load_codebooks(table_names: list[str]) -> dict[str, dict]:
    """Column metadata per table; columns with "values_label" are categorical."""
    codebooks = {}

    for table_name in table_names:
        path = JSON_DIR / codebook_json_name(table_name)

        if not path.exists():
            raise FileNotFoundError(f"Missing codebook JSON file: {path}")

        codebooks[table_name] = json.loads(path.read_text(encoding="utf-8"))

    return codebooks


def keep_column_blocks(text: str, columns: set[str]) -> str:
    """Keep only the 'Column "x" means: ...' blocks of the given columns."""
    blocks = text.split("\n\n")
    kept = [
        b for b in blocks
        if not b.startswith('Column "') or b.split('"', 2)[1] in columns
    ]
    return "\n\n".join(kept)


def nameable_columns(catalog: TableCatalog) -> dict[str, list[str]]:
    """Columns a question can name unambiguously (see TableCatalog.display_name).

    The others are hidden from the LLM: a plan using them would be rejected
    as ambiguous_meaning, so showing them only wastes repair attempts.
    v4 also hides columns without a codebook meaning (18 in ii_ah, e.g.
    ah05n): a question could only name them by their code.
    """
    def shown(table: str, column: str) -> bool:
        if catalog.display_name(table, column) is None:
            return False
        return column in NOT_REQUIRED or bool(catalog.codebook_entry(table, column).get("meaning"))

    return {
        table: [str(c) for c in df.columns if shown(table, str(c))]
        for table, df in catalog.tables.items()
    }


def build_description(
    table_names: list[str],
    keep_columns: dict[str, list[str]] | None = None,
) -> str:
    parts = []

    for table_name in table_names:
        text_name = metadata_text_name(table_name)
        text = load_metadata_text(table_name)

        if keep_columns is not None:
            text = keep_column_blocks(text, set(keep_columns[table_name]))

        parts.append(
            f"TABLE: {table_name}\n"
            f"TEXT FILE: {text_name}\n"
            f"{text}"
        )

    return "\n\n".join(parts)


# =====================
# SCRIPT NAMING / SAVING
# =====================

def get_next_query_index(version: int) -> int:
    pattern = re.compile(r"query_(\d{6})\.py$")

    max_index = 0

    for path in get_generated_script_dir(version).glob("query_*.py"):
        match = pattern.match(path.name)

        if match:
            index = int(match.group(1))
            max_index = max(max_index, index)

    return max_index + 1


def script_path_from_index(index: int, version: int) -> Path:
    return get_generated_script_dir(version) / f"query_{index:06d}.py"


def plan_path_from_index(index: int, version: int) -> Path:
    return get_generated_script_dir(version) / f"query_{index:06d}.json"


def save_python_code(code: str, query_index: int, version: int) -> Path:
    script_path = script_path_from_index(query_index, version=version)

    if script_path.exists():
        raise FileExistsError(
            f"Refusing to overwrite existing script: {script_path}"
        )

    script_path.write_text(code, encoding="utf-8")

    return script_path


# =====================
# CSV APPEND
# =====================

def append_row(row: dict, version: int) -> None:
    csv_path = get_csv_path(version)

    df = pd.read_csv(csv_path, dtype={"seed": str})

    row_df = pd.DataFrame([row], columns=CSV_COLUMNS_V4).astype({"seed": str})

    df = pd.concat(
        [df, row_df],
        ignore_index=True,
    )

    df.to_csv(csv_path, index=False)


# =====================
# ONE QUERY GENERATION
# =====================

def build_generation_prompt(
    table_names: list[str],
    number_of_nested_queries: int,
    bias: str | None,
    seed: int | None,
) -> tuple[TableCatalog, str, list[str]]:
    """The catalog of the query's tables, the plan-generation prompt and the
    imposed columns ("table.column", one per table). With a seed, the prompt
    and the columns are reproducible (seed=None: fresh randomness)."""
    tables = load_tables(table_names)
    catalog = TableCatalog(
        tables=tables,
        codebooks=load_codebooks(table_names),
        metadata=load_table_metadata(DATA_DIR / "table_metadata.json"),
    )
    # The LLM only sees columns a question can name; the full tables stay in
    # the catalog, so validation and compilation are unaffected.
    visible = nameable_columns(catalog)
    dataframe_description = build_description(table_names, keep_columns=visible)
    required = draw_required_columns(seed, {t: visible[t] for t in table_names}, tables)

    prompt = build_query_plan_prompt(
        dataframes={t: tables[t][visible[t]] for t in table_names},
        dataframe_description=dataframe_description,
        number_of_nested_queries=number_of_nested_queries,
        n_sample_rows=3,
        bias=bias,
        random_seed=seed,
        required_columns=[
            (t, c, catalog.display_name(t, c)) for t, c in (r.split(".", 1) for r in required)
        ],
        categorical_columns={
            t: {c for c in visible[t] if catalog.codebook_entry(t, c).get("values_label")}
            for t in table_names
        },
    )
    return catalog, prompt, required


def generate_one_query(
    table_names: list[str],
    client: OpenAI,
    query_index: int,
    version: int,
    model: str = GENERATION_MODEL,
    number_of_nested_queries: int = 2,
    bias: str | None = None,
    max_repair_attempts: int = 2,
    logger: logging.Logger | None = None,
    seed: int | None = None,
) -> dict:
    logger = logger or logging.getLogger(__name__)
    catalog, prompt, required = build_generation_prompt(table_names, number_of_nested_queries, bias, seed)
    logger.info(f"Required columns: {required}")

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a query-planning assistant. "
                    "Return valid JSON only."
                ),
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        response_format={"type": "json_object"},
    )

    try:
        output = parse_llm_json_response(response)
        query_plan = extract_query_plan(output)
    except Exception as e:
        # Unreadable first answer (e.g. no "query_plan" field): still logged,
        # so every seed tried appears in plan_attempts.csv.
        attempt = {"issues": [f"{type(e).__name__}: {e}"]}
        append_attempts_log(version, query_index, "rejected", [attempt], bias, table_names, seed, required)
        raise

    # Schema, semantic and post-execution checks; any failure sends the plan
    # (never the Python) back to the LLM for repair.
    try:
        repair_result = validate_or_repair_query_plan(
            query_plan=query_plan,
            client=client,
            model=model,
            max_repair_attempts=max_repair_attempts,
            catalog=catalog,
            quality_checks="error",
            execute=True,
            required_columns=required,
            extra_checks=(count_differs_from_rows,) if bias == "count_column" else (),
        )
    except PlanRepairError as e:
        log_attempts(logger, e.attempts)
        append_attempts_log(version, query_index, "rejected", e.attempts, bias, table_names, seed, required)
        raise

    log_attempts(logger, repair_result["attempts"])
    logger.info(f"Plan accepted after {repair_result['n_plans']} plan(s)")
    append_attempts_log(version, query_index, "accepted", repair_result["attempts"], bias, table_names, seed, required)

    validated_plan = repair_result["validated_plan"]

    # Deterministic: the question is derived from the plan, not an LLM. Built
    # before anything is saved: a plan whose question would not ask for every
    # output column (QuestionCoverageError) leaves no files behind.
    question = verbalize_plan(
        validated_plan,
        catalog,
        schema=repair_result["plan_schema"],
        **QUESTION_OPTIONS,
    )

    # The stored plan is the source of truth; code is compiled from it.
    plan_path = save_query_plan(
        validated_plan,
        plan_path_from_index(query_index, version=version),
    )

    # The code that was executed and checked (compiled from the plan).
    python_code = repair_result["execution"].code

    script_path = save_python_code(
        code=python_code,
        query_index=query_index,
        version=version,
    )

    relative_script_path = script_path.relative_to(PROCESSED_ROOT)

    row = {
        "question": question,
        "query_plan_path": str(plan_path.relative_to(PROCESSED_ROOT)),
        "python_script_path": str(relative_script_path),
        "tables": json.dumps(table_names, ensure_ascii=False),
        "text": json.dumps(
            [metadata_text_name(t) for t in table_names],
            ensure_ascii=False,
        ),
        "source_dataset": SOURCE_DATASET,
        "check_if_code_works": "no",
        "bias": bias or "",
        "number_of_nested_queries": number_of_nested_queries,
        "error_message": "",
        "plan_attempts": repair_result["n_plans"],
        "seed": "" if seed is None else seed,
        "required_columns": json.dumps(required),
    }

    append_row(row, version=version)

    return row


# =====================
# MAIN
# =====================

def main(
    n_queries: int = 10,
    min_extra_tables: int = 2,
    max_extra_tables: int = 4,
    model: str = GENERATION_MODEL,
    version: int = VERSION,
    bias_override: str | None = None,
    max_repair_attempts: int = 2,
    run_seed: int | None = None,
) -> None:
    if bias_override is not None and version == 1:
        raise ValueError("--bias requires --version 2 or 3 (v1 has no biases).")

    check_environment(version=version)

    load_dotenv()

    # Routes the model to OpenAI (gpt-*, API_KEY) or Hugging Face (HF_TOKEN),
    # with retries and thinking removed from the answer (llm_backend.py).
    client = LLMClient()

    logger = setup_logging(version=version)

    if run_seed is None:
        run_seed = random.SystemRandom().randrange(2**32)

    next_index = get_next_query_index(version=version)

    logger.info(f"Version: {version}  |  Model: {model}")
    logger.info(
        f"Queries requested: {n_queries}  |  "
        f"Extra tables per query: random in [{min_extra_tables}, {max_extra_tables}]"
    )
    logger.info(f"Starting script index: {next_index:06d}  |  run seed: {run_seed}")

    n_succeeded = 0
    n_failed = 0
    plans_per_accepted_query = []
    run_start = time.perf_counter()

    for offset in range(n_queries):
        query_index = next_index + offset
        seed = query_seed(run_seed, query_index)
        table_names, number_of_nested_queries = draw_query_setup(
            seed, min_extra_tables, max_extra_tables
        )
        bias = bias_override or get_bias_for_query_index(
            version=version, query_index=query_index
        )

        logger.info("=" * 80)
        logger.info(
            f"Query {offset + 1}/{n_queries}  |  script index {query_index:06d}  |  "
            f"bias={bias}  |  nested_queries={number_of_nested_queries}  |  seed={seed}"
        )
        logger.info(f"Tables: {table_names} ({len(table_names) - 1} extra)")
        logger.info(f"Number of nested queries planned: {number_of_nested_queries} ")

        query_start = time.perf_counter()

        try:
            row = generate_one_query(
                table_names=table_names,
                client=client,
                query_index=query_index,
                version=version,
                model=model,
                number_of_nested_queries=number_of_nested_queries,
                bias=bias,
                max_repair_attempts=max_repair_attempts,
                logger=logger,
                seed=seed,
            )

            elapsed = time.perf_counter() - query_start
            n_succeeded += 1
            plans_per_accepted_query.append(row["plan_attempts"])

            logger.info(f"OK ({elapsed:.1f}s) -> {row['python_script_path']}")
            logger.info(f"Question: {row['question']}")

        except Exception as e:
            elapsed = time.perf_counter() - query_start
            n_failed += 1

            logger.error(
                f"FAILED ({elapsed:.1f}s) for tables {table_names}: "
                f"{type(e).__name__}: {e}"
            )

        logger.info(
            f"Progress: {offset + 1}/{n_queries} done "
            f"({n_succeeded} succeeded, {n_failed} failed)"
        )

    total_elapsed = time.perf_counter() - run_start

    logger.info("=" * 80)
    logger.info(
        f"Run complete: {n_succeeded} succeeded, {n_failed} failed, "
        f"{total_elapsed:.1f}s total"
    )
    if plans_per_accepted_query:
        mean_plans = sum(plans_per_accepted_query) / len(plans_per_accepted_query)
        logger.info(
            f"Plans tried per accepted query: mean {mean_plans:.2f}, "
            f"max {max(plans_per_accepted_query)}  "
            f"(details: {get_attempts_log_path(version)})"
        )
    logger.info(
        f"Next script index for a future run: "
        f"{get_next_query_index(version=version):06d}"
    )


def cli(argv: list[str] | None = None) -> None:
    """Command line of this version (run through SQL_TYPE_Generation.py --version N)."""
    parser = argparse.ArgumentParser(description=f"Generate v{VERSION} queries.")
    parser.add_argument("--n-queries", type=int, default=1)
    parser.add_argument(
        "--min-extra-tables",
        type=int,
        default=2,
        help="Minimum number of extra tables beyond ii_portad, randomized per query.",
    )
    parser.add_argument(
        "--max-extra-tables",
        type=int,
        default=4,
        help="Maximum number of extra tables beyond ii_portad, randomized per query.",
    )
    parser.add_argument("--model", type=str, default=GENERATION_MODEL)
    parser.add_argument(
        "--max-repair-attempts",
        type=int,
        default=2,
        help="How many times the LLM may repair a rejected plan (plans tried = this + 1).",
    )
    parser.add_argument(
        "--bias",
        type=str,
        choices=BIAS_ROTATION,
        default=None,
        help="v2/v3 only: force this bias for every query instead of rotating.",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Run seed (default: random, printed in the log). Each query's seed "
        "is derived from it and its script index, and stored in the CSV.",
    )
    args = parser.parse_args(argv)

    main(
        n_queries=args.n_queries,
        min_extra_tables=args.min_extra_tables,
        max_extra_tables=args.max_extra_tables,
        model=args.model,
        version=VERSION,
        bias_override=args.bias,
        max_repair_attempts=args.max_repair_attempts,
        run_seed=args.seed,
    )

if __name__ == "__main__":
    cli()
