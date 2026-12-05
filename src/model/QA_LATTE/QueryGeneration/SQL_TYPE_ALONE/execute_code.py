from typing import Any

import pandas as pd

from .query_plan_schema import validate_query_plan
from .json_to_pandas import compile_query_plan
from .plan_semantics import TableCatalog


def get_required_tables(plan_json: dict) -> set[str]:
    plan = validate_query_plan(plan_json)

    required_tables = set()

    for node in plan.nodes:
        if node.operation == "scan":
            required_tables.add(node.table)

    return required_tables


def execute_query_plan(
    plan_json: dict,
    tables: dict[str, pd.DataFrame],
    codebooks: dict[str, dict[str, Any]] | None = None,
):
    required_tables = get_required_tables(plan_json)

    missing_tables = required_tables - set(tables.keys())

    if missing_tables:
        raise ValueError(
            f"Missing required table(s): {sorted(missing_tables)}. "
            f"Available tables: {sorted(tables.keys())}"
        )

    catalog = TableCatalog(tables=tables, codebooks=codebooks or {})
    code = compile_query_plan(plan_json, catalog)

    namespace = {}

    exec(code, namespace)

    run_query = namespace["run_query"]

    return run_query(tables)
