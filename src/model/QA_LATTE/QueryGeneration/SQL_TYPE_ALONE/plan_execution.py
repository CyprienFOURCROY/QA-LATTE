# plan_execution.py
#
# Run a validated plan on the real tables and check the answer.
#
# Some problems can only be seen on the data, so they are checked after
# execution, with the same issue categories as plan_semantics.py:
#
#   runtime    the compiled code raised an exception
#   ambiguity  tie_at_limit: a sort + limit cuts between two rows with the
#              same sort value, so which rows are kept depends on tie-breaking,
#              which the plan (and the question) does not specify. The
#              message lists the nearby n that cut between different values
#              (the repair model does not see the data)
#   quality    empty_answer: the answer has no rows
#
# All of them raise PlanSemanticError, so they go through the same LLM plan
# repair loop as the static checks.

from __future__ import annotations

import warnings
from dataclasses import dataclass, field
from typing import Any

import pandas as pd

from .json_to_pandas import emit_pandas_code
from .plan_semantics import (
    PlanIssue,
    PlanQualityWarning,
    PlanSchema,
    PlanSemanticError,
    QualityMode,
    TableCatalog,
    infer_plan_schema,
    order_source,
)
from .query_plan_schema import QueryPlan, validate_query_plan


@dataclass
class ExecutionResult:
    answer: pd.DataFrame
    code: str
    warnings: list[PlanIssue] = field(default_factory=list)


def _same(a: Any, b: Any) -> bool:
    if pd.isna(a) and pd.isna(b):
        return True
    return bool(a == b)


def clean_cuts(values: pd.Series, n: int, k: int = 4) -> list[int]:
    """The k values of limit n closest to n (n itself excluded) that cut
    between two different sort values, so they keep a well-defined set of
    rows. Cuts that keep every row are not listed (the limit would do
    nothing)."""
    v = values.reset_index(drop=True)
    nxt = v.shift(-1)
    tied = (v == nxt) | (v.isna() & nxt.isna())
    cuts = [i + 1 for i in range(len(v) - 1) if not tied.iloc[i]]
    return sorted(sorted((c for c in cuts if c != n), key=lambda c: (abs(c - n), c))[:k])


def _tie_fix(values: pd.Series, n: int) -> str:
    cuts = clean_cuts(values, n)
    if not cuts:
        return ("No value of n avoids a tie on this column: sort by another "
                "column without ties at the cut-off.")
    words = ", ".join(map(str, cuts[:-1])) + (" or " if len(cuts) > 1 else "") + str(cuts[-1])
    return (f"On this data, n = {words} would cut between different values; "
            "use one of them, or sort by a column without ties at the cut-off.")


def constant_metrics(plan: QueryPlan, schema: PlanSchema, answer: pd.DataFrame) -> list[PlanIssue]:
    """Computed columns of the answer that have one value on every row.

    A derived aggregate that is constant across all output rows (e.g. a
    per-household count that is always 1, averaged per group) carries no
    information; it usually comes from counting a table with one row per key.
    Only checked when the answer has at least 2 rows.
    """
    if len(answer) < 2:
        return []
    output = next(n for n in plan.nodes if n.id == plan.output)
    issues = []
    for column in schema.output_schema.columns:
        if column.is_raw or column.physical not in answer.columns:
            continue
        values = answer[column.physical]
        if values.nunique(dropna=False) == 1:
            issues.append(PlanIssue(
                "quality", "constant_metric", plan.output, output.operation,
                f"'{column.name}' is {values.iloc[0]!r} on all {len(answer)} rows "
                "of the answer, so it carries no information. It often counts "
                "rows of a table with one row per key; drop it or compute "
                "something that varies.",
            ))
    return issues


def execute_plan(
    plan: QueryPlan | dict[str, Any],
    catalog: TableCatalog,
    schema: PlanSchema | None = None,
    quality_checks: QualityMode = "error",
    extra_checks: tuple = (),
) -> ExecutionResult:
    """Execute a plan and run the post-execution checks, or raise.

    extra_checks: callables f(plan, schema, results) -> list[PlanIssue], where
    results maps every node id to its output (e.g. a version's bias check)."""
    if isinstance(plan, dict):
        plan = validate_query_plan(plan)
    if schema is None:
        schema = infer_plan_schema(plan, catalog, quality_checks="off")

    code = emit_pandas_code(plan, schema)
    namespace: dict[str, Any] = {}

    try:
        exec(emit_pandas_code(plan, schema, trace=True), namespace)
        results = namespace["run_query"](catalog.tables)
    except Exception as e:  # any pandas error is a plan to repair
        raise PlanSemanticError([
            PlanIssue("runtime", "runtime_error", None, None, f"{type(e).__name__}: {e}")
        ]) from e

    answer = results[plan.output]
    issues: list[PlanIssue] = []

    for node in plan.nodes:
        if node.operation != "limit":
            continue
        kind, sort_node = order_source(plan, node.input)
        if kind != "sort":
            continue
        rows = results[node.input]
        if len(rows) <= node.n:
            continue
        column = schema.nodes[sort_node.id].resolved["by"]
        last_kept, first_dropped = rows[column].iloc[node.n - 1], rows[column].iloc[node.n]
        if _same(last_kept, first_dropped):
            issues.append(PlanIssue(
                "ambiguity", "tie_at_limit", node.id, node.operation,
                f"rows {node.n} and {node.n + 1} of {node.input} have the same "
                f"'{column}' ({last_kept}), so which {node.n} rows are kept "
                "depends on tie-breaking, which the plan does not specify. "
                + _tie_fix(rows[column], node.n),
            ))

    if quality_checks != "off":
        issues.extend(constant_metrics(plan, schema, answer))

    for check in extra_checks:
        issues.extend(check(plan, schema, results))

    if quality_checks != "off" and len(answer) == 0:
        output_operation = next(n.operation for n in plan.nodes if n.id == plan.output)
        issues.append(PlanIssue(
            "quality", "empty_answer", plan.output, output_operation,
            "the answer has no rows. Relax a filter or choose other values.",
        ))

    ambiguity = [i for i in issues if i.category == "ambiguity"]
    quality = [i for i in issues if i.category == "quality"]

    if ambiguity or (quality and quality_checks == "error"):
        raise PlanSemanticError(ambiguity + (quality if quality_checks == "error" else []))

    if quality and quality_checks == "warn":
        for issue in quality:
            warnings.warn(str(issue), PlanQualityWarning, stacklevel=2)

    return ExecutionResult(answer=answer, code=code, warnings=quality if quality_checks == "warn" else [])
