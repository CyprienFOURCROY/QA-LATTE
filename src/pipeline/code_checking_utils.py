import json
from pathlib import Path
from typing import Any

import pandas as pd

from src.pipeline import data_paths


ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_ROOT = ROOT / "raw_data"
PROCESSED_ROOT = ROOT / "processed"

CSV_COLUMNS = [
    "question",
    "query_plan_path",
    "python_script_path",
    "tables",
    "text",
    "source_dataset",
    "check_if_code_works",
    "bias",
    "number_of_nested_queries",
    "error_message",
    "plan_attempts",
    "seed",
]


def get_csv_path(version: int) -> Path:
    return PROCESSED_ROOT / f"dataset_query_v{version}.csv"


def load_dataset_csv(version: int) -> pd.DataFrame:
    csv_path = get_csv_path(version)

    if not csv_path.exists():
        raise FileNotFoundError(f"CSV not found: {csv_path}")

    # seed: the query's random seed (generation), kept as text; empty for
    # queries generated before seeds were stored.
    df = pd.read_csv(csv_path, dtype={"seed": str})

    missing = [col for col in CSV_COLUMNS if col not in df.columns]

    if missing:
        raise ValueError(f"Missing CSV columns: {missing}")

    # Free-text columns that default to "" -- if every row happens to be
    # empty, pandas infers an all-NaN float64 column, and later assigning a
    # real string into a single cell (e.g. an error message) then triggers a
    # dtype-incompatible warning (a hard error in future pandas). Force these
    # to string dtype on load so they stay stable regardless of content.
    for col in ("bias", "error_message", "seed"):
        if col in df.columns:
            df[col] = df[col].fillna("").astype(str)

    return df


def save_dataset_csv(df: pd.DataFrame, version: int) -> None:
    # Common columns first, then any column a version adds (v4: required_columns).
    df = df[CSV_COLUMNS + [c for c in df.columns if c not in CSV_COLUMNS]]
    df.to_csv(get_csv_path(version), index=False)


def parse_json_list(value: Any) -> list[str]:
    if isinstance(value, list):
        return value

    if pd.isna(value):
        return []

    return json.loads(value)


def get_dataset_dir(source_dataset: str, version: int | None = None) -> Path:
    """The data folder of this version (v4 on: tables without `ls`, see data_paths.py)."""
    return data_paths.dataset_dir(source_dataset, version)


def load_tables_for_row(row: pd.Series, version: int | None = None) -> dict[str, pd.DataFrame]:
    source_dataset = row["source_dataset"]
    table_names = parse_json_list(row["tables"])

    dataset_dir = get_dataset_dir(source_dataset, version)

    tables = {}

    for table_name in table_names:
        path = dataset_dir / f"{table_name}.dta"

        if not path.exists():
            raise FileNotFoundError(f"Missing table file: {path}")

        tables[table_name] = pd.read_stata(path)

    return tables


def load_python_script(row: pd.Series) -> str:
    script_path = PROCESSED_ROOT / row["python_script_path"]

    if not script_path.exists():
        raise FileNotFoundError(f"Missing Python script: {script_path}")

    return script_path.read_text(encoding="utf-8")


def execute_python_script_code(
    code: str,
    tables: dict[str, pd.DataFrame],
) -> pd.DataFrame:
    namespace = {}

    exec(code, namespace)

    if "run_query" not in namespace:
        raise NameError("Generated script does not define run_query(tables).")

    result = namespace["run_query"](tables)

    if not isinstance(result, pd.DataFrame):
        raise TypeError(
            f"run_query(tables) must return a pandas DataFrame, got {type(result)}"
        )

    return result


def load_catalog_for_row(row: pd.Series, tables: dict[str, pd.DataFrame], version: int | None = None):
    """Tables plus codebooks and row units, as used to compile the plan."""
    from src.model.QA_LATTE.QueryGeneration.SQL_TYPE_ALONE import (
        TableCatalog,
        load_table_metadata,
    )

    dataset_dir = get_dataset_dir(row["source_dataset"], version)
    codebooks = {}

    for table_name in tables:
        path = dataset_dir / "codebook_json" / f"{table_name}_enriched_with_missing_values.json"
        codebooks[table_name] = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}

    return TableCatalog(
        tables=tables,
        codebooks=codebooks,
        metadata=load_table_metadata(dataset_dir / "table_metadata.json"),
    )


def check_plan_matches_code(row: pd.Series, code: str, tables: dict[str, pd.DataFrame], version: int | None = None) -> str:
    """"" if the stored script is exactly what the stored plan compiles to,
    otherwise a description of the mismatch."""
    from src.model.QA_LATTE.QueryGeneration.SQL_TYPE_ALONE import (
        compile_query_plan,
        load_query_plan,
    )

    plan_path = PROCESSED_ROOT / row["query_plan_path"]

    if not plan_path.exists():
        return f"Missing query plan: {plan_path}"

    expected = compile_query_plan(load_query_plan(plan_path), load_catalog_for_row(row, tables, version))

    if expected != code:
        return (
            f"{row['python_script_path']} is not what {row['query_plan_path']} "
            "compiles to: the script was edited or the compiler changed."
        )

    return ""


def _report_failure(row: pd.Series, error_message: str) -> None:
    print("\n" + "=" * 80)
    print("FAILED SCRIPT")
    print(row["python_script_path"])
    print("-" * 80)
    print(error_message)
    print("=" * 80 + "\n")


def check_generated_code_for_row(row: pd.Series, version: int | None = None) -> tuple[str, str]:
    """Returns (status, error_message).

    status:
      "yes"                 the script matches its plan and runs
      "plan_code_mismatch"  the script is not what the stored plan compiles to
      "runtime_error"       the script raised, or did not return a DataFrame
    error_message is "" on success.
    """
    try:
        code = load_python_script(row)
        tables = load_tables_for_row(row, version)

        mismatch = check_plan_matches_code(row, code, tables, version)

        if mismatch:
            _report_failure(row, mismatch)
            return "plan_code_mismatch", mismatch

        result = execute_python_script_code(code=code, tables=tables)

        if not isinstance(result, pd.DataFrame):
            error_message = f"run_query(tables) must return a pandas DataFrame, got {type(result)}"
            _report_failure(row, error_message)
            return "runtime_error", error_message

        return "yes", ""

    except Exception as e:
        error_message = f"{type(e).__name__}: {e}"
        _report_failure(row, error_message)
        return "runtime_error", error_message
