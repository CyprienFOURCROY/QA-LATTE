# json_to_pandas.py
#
# Deterministic compiler: validated query plan -> pandas run_query(tables).
#
# The compiler makes no choice that is not written in the plan. Every column
# reference is resolved by infer_plan_schema (plan_semantics.py) against the
# real table schemas, which rejects ambiguous plans; the compiler only emits
# the physical names that resolution produced. Join collisions are renamed to
# qualified names (<table>.<column>) explicitly before merging, so pandas never
# adds _x/_y suffixes.
#
# pandas defaults that affect the answer are written out in the generated code
# instead of being left to the installed pandas version:
#   groupby(..., dropna=True, sort=True)   rows with a missing key are dropped,
#                                          groups are ordered by key
#   merge(..., sort=False)                 row order follows the inputs
#   sort_values(..., kind="stable")        ties keep their previous order

from typing import Any

from .plan_semantics import PlanSchema, TableCatalog, infer_plan_schema
from .query_plan_schema import QueryPlan, validate_query_plan


def compile_condition(df_name: str, column: str, operator: str, value: Any) -> str:
    col = f"{df_name}[{column!r}]"
    value = repr(value)

    if operator == "=":
        return f"{col} == {value}"
    if operator == "!=":
        return f"{col} != {value}"
    if operator in {">", ">=", "<", "<="}:
        return f"{col} {operator} {value}"
    if operator == "in":
        return f"{col}.isin({value})"
    if operator == "not_in":
        return f"~{col}.isin({value})"
    if operator == "contains":
        # Literal substring test: the plan value is never read as a regex.
        return f"{col}.str.contains({value}, regex=False, na=False)"

    raise ValueError(f"Unsupported operator: {operator}")


def _renamed(df_name: str, renames: dict[str, str]) -> str:
    if not renames:
        return df_name
    return f"{df_name}.rename(columns={renames!r})"


def emit_pandas_code(plan: QueryPlan, schema: PlanSchema, trace: bool = False) -> str:
    """Emit run_query(tables) from a plan and its inferred schema.

    trace=True makes run_query return every node's result as a dict (used by
    post-execution checks); the stored benchmark code always uses trace=False.
    """
    lines = [
        "import pandas as pd",
        "",
        "def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:",
    ]

    for node in plan.nodes:
        out = node.id
        resolved = schema.nodes[node.id].resolved

        if node.operation == "scan":
            lines.append(f"    {out} = tables[{node.table!r}].copy()")

        elif node.operation == "filter":
            conditions = [
                compile_condition(
                    node.input,
                    resolved[f"conditions[{i}].column"],
                    cond.operator,
                    cond.value,
                )
                for i, cond in enumerate(node.conditions)
            ]
            mask = " & ".join(f"({c})" for c in conditions)
            lines.append(f"    {out} = {node.input}[{mask}].copy()")

        elif node.operation == "select":
            lines.append(f"    {out} = {node.input}[{resolved['columns']!r}].copy()")

        elif node.operation == "join":
            left = _renamed(node.left_input, resolved["left_rename"])
            right = _renamed(node.right_input, resolved["right_rename"])
            lines.append(
                f"    {out} = {left}.merge("
                f"{right}, "
                f"left_on={resolved['left_on']!r}, "
                f"right_on={resolved['right_on']!r}, "
                f"how={node.join_type!r}, sort=False"
                f")"
            )

        elif node.operation in {"semi_join", "anti_join"}:
            negate = "~" if node.operation == "anti_join" else ""
            lines.append(
                f"    {out} = {node.left_input}["
                f"{negate}{node.left_input}[{resolved['left_on']!r}].isin("
                f"{node.right_input}[{resolved['right_on']!r}]"
                f")"
                f"].copy()"
            )

        elif node.operation == "groupby":
            columns = [
                resolved[f"aggregations[{i}].column"]
                for i in range(len(node.aggregations))
            ]

            if node.by:
                agg_parts = [
                    f"{agg.alias}=({column!r}, {agg.function!r})"
                    for agg, column in zip(node.aggregations, columns)
                ]
                lines.append(
                    f"    {out} = {node.input}.groupby("
                    f"{resolved['by']!r}, as_index=False, dropna=True, sort=True"
                    f").agg({', '.join(agg_parts)})"
                )
            else:
                # by=[] aggregates the whole input to a single-row DataFrame
                # (pandas raises on groupby([]), so this is compiled directly).
                scalar_parts = [
                    f"{agg.alias!r}: [{node.input}[{column!r}].{agg.function}()]"
                    for agg, column in zip(node.aggregations, columns)
                ]
                lines.append(f"    {out} = pd.DataFrame({{{', '.join(scalar_parts)}}})")

        elif node.operation == "sort":
            lines.append(
                f"    {out} = {node.input}.sort_values("
                f"{resolved['by']!r}, ascending={node.ascending!r}, kind='stable'"
                f")"
            )

        elif node.operation == "limit":
            lines.append(f"    {out} = {node.input}.head({node.n})")

        elif node.operation == "scalar_filter":
            scalar = f"{out}_scalar"
            branch = node.scalar_input
            col = f"{node.input}[{resolved['column']!r}]"
            operator = "==" if node.operator == "=" else node.operator

            # Safety net behind static validation: never silently pick a row.
            message = (
                f"scalar_filter {out}: scalar branch {branch} must return "
                "exactly one row, got "
            )
            lines.append(f"    if len({branch}) != 1:")
            lines.append(f"        raise ValueError({message!r} + str(len({branch})))")
            lines.append(f"    {scalar} = {branch}[{resolved['scalar_column']!r}].item()")
            lines.append(f"    {out} = {node.input}[{col} {operator} {scalar}].copy()")

        else:
            raise ValueError(f"Unsupported operation: {node.operation}")

    lines.append("")
    if trace:
        ids = ", ".join(f"{node.id!r}: {node.id}" for node in plan.nodes)
        lines.append(f"    return {{{ids}}}")
    else:
        lines.append(f"    return {plan.output}")

    return "\n".join(lines)


def compile_query_plan(
    plan_json: QueryPlan | dict[str, Any],
    catalog: TableCatalog,
) -> str:
    """Compile a plan to pandas code. Raises PlanSemanticError on ambiguity.

    Quality checks are not repeated here: they belong to generation-time
    validation (validate_or_repair_query_plan), not to compilation.
    """
    plan = validate_query_plan(plan_json) if isinstance(plan_json, dict) else plan_json
    schema = infer_plan_schema(plan, catalog, quality_checks="off")

    return emit_pandas_code(plan, schema)
