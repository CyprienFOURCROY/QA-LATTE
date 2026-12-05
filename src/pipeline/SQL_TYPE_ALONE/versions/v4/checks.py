"""Post-execution check of the v4 count bias ("count_column").

The plan must contain at least one "count" aggregation over a column that has
missing values among the counted rows, so that COUNT(column) differs from
COUNT(*) (the number of rows) in at least one group. Run by execute_plan on
every node's result (extra_checks); a failure goes back to the LLM for repair.
"""

import pandas as pd

from src.model.QA_LATTE.QueryGeneration.SQL_TYPE_ALONE.plan_semantics import PlanIssue


def _columns_with_missing(schema, node_id: str, rows: pd.DataFrame, k: int = 6) -> list[str]:
    """Raw columns of a node's output that have missing values (repair hint)."""
    names = [c.physical for c in schema.nodes[node_id].columns if c.is_raw and c.physical in rows.columns]
    return [n for n in names if rows[n].isna().any()][:k]


def count_differs_from_rows(plan, schema, results: dict[str, pd.DataFrame]) -> list[PlanIssue]:
    counted, hints = [], []
    for node in plan.nodes:
        if node.operation != "groupby":
            continue
        resolved = schema.nodes[node.id].resolved
        rows = results[node.input]
        by = list(resolved.get("by", []))
        for i, aggregation in enumerate(node.aggregations):
            if aggregation.function != "count":
                continue
            column = resolved.get(f"aggregations[{i}].column")
            if column is None or column not in rows.columns:
                continue
            if by:
                groups = rows.groupby(by, dropna=True, sort=True)
                differs = bool((groups[column].count() != groups.size()).any())
            else:
                differs = int(rows[column].count()) != len(rows)
            if differs:
                return []
            counted.append(f"'{aggregation.column}' in {node.id}")
        missing = _columns_with_missing(schema, node.input, rows)
        if missing:
            hints.append(f"columns with missing values among the rows of {node.input}: {', '.join(missing)}")

    found = (
        f"Every count here ({', '.join(counted)}) equals the number of rows in every group: "
        "the counted column has no missing values among these rows."
        if counted else "The plan has no count aggregation."
    )
    hint = (" For example, " + "; ".join(hints) + ".") if hints else ""
    return [PlanIssue(
        "quality", "count_equals_rows", None, None,
        "this query must count a column that has missing values among the counted rows, so that "
        "the count of that column (COUNT(column)) is lower than the number of rows (COUNT(*)) "
        f"in at least one group. {found}{hint}",
    )]
