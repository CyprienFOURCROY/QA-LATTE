"""Regenerate every question from its stored plan (no LLM, no API call).

The question is a pure function of the plan, the codebooks and the table
metadata, so after a change to the question rules (question_from_plan.py) the
whole benchmark can be re-phrased without generating new plans.

    python3 src/pipeline/SQL_TYPE_ALONE/SQL_TYPE_Regenerate_Questions.py --version 2 [--dry-run]

A version's wording options (QUESTION_OPTIONS in versions/vN/generation.py,
e.g. v4's answer_counts) are applied, as at generation time.
"""

import sys
import argparse
import importlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from src.model.QA_LATTE.QueryGeneration.SQL_TYPE_ALONE import (
    load_query_plan,
    verbalize_plan,
)
from src.pipeline.code_checking_utils import (
    PROCESSED_ROOT,
    load_catalog_for_row,
    load_dataset_csv,
    load_tables_for_row,
    save_dataset_csv,
)


def question_options(version: int) -> dict:
    """The version's verbalize_plan options ({} if it defines none)."""
    try:
        module = importlib.import_module(f"src.pipeline.SQL_TYPE_ALONE.versions.v{version}.generation")
    except ModuleNotFoundError:
        return {}
    return dict(getattr(module, "QUESTION_OPTIONS", {}))


def main(version: int = 1, dry_run: bool = False) -> None:
    df = load_dataset_csv(version=version)
    options = question_options(version)
    changed = 0

    for idx, row in df.iterrows():
        tables = load_tables_for_row(row, version)
        catalog = load_catalog_for_row(row, tables, version)
        plan = load_query_plan(PROCESSED_ROOT / row["query_plan_path"])
        question = verbalize_plan(plan, catalog, **options)

        if question != row["question"]:
            df.loc[idx, "question"] = question
            changed += 1
            print(f"{'Would update' if dry_run else 'Updated'} {Path(row['python_script_path']).stem}")
            if dry_run:
                print(f"  before: {row['question']}\n  after:  {question}")

    if not dry_run:
        save_dataset_csv(df, version=version)
    print(f"{changed} of {len(df)} question(s) {'would change' if dry_run else 'changed'}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", type=int, default=3, help="benchmark version (selects the vN folders)")
    parser.add_argument("--dry-run", action="store_true", help="print the changes, save nothing")
    args = parser.parse_args()

    main(version=args.version, dry_run=args.dry_run)
