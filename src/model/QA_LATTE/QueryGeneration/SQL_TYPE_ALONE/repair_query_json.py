# repair_json_query.py

import json
from typing import Any

from pydantic import ValidationError
from openai import OpenAI

from .llm_backend import GENERATION_MODEL

from typing import get_args

from .query_plan_schema import QueryNode, validate_query_plan
from .plan_execution import execute_plan
from .plan_semantics import (
    PlanSemanticError,
    QualityMode,
    TableCatalog,
    infer_plan_schema,
)


# The node operations the schema accepts, in schema order.
OPERATIONS = [
    get_args(node.model_fields["operation"].annotation)[0]
    for node in get_args(get_args(QueryNode)[0])
]


REPAIR_SYSTEM_PROMPT = """
You are a JSON repair assistant.

Your task is to repair an invalid JSON query plan so that it matches a strict
Pydantic schema and the semantic rules below. Fix every listed error; keep the
rest of the analysis unchanged.

Return valid JSON only.
Do not return markdown.
Do not explain anything.

Forbidden fields:
- condition
- left
- right
- on
- how
- agg
- as
- expressions inside select

Required replacements:
- use conditions, not condition
- use left_input and right_input, not left and right
- use left_on and right_on, not on
- use join_type, not how
- use function and alias, not agg and as
- aggregations must be a list, not a dictionary

Filter nodes must look like:

{
  "id": "n2",
  "operation": "filter",
  "input": "n1",
  "conditions": [
    {
      "column": "ent",
      "operator": "=",
      "value": 20
    }
  ]
}

Join nodes must look like:

{
  "id": "n4",
  "operation": "join",
  "left_input": "n1",
  "right_input": "n2",
  "left_on": "folio",
  "right_on": "folio",
  "join_type": "inner"
}

Semi-join nodes must look like:

{
  "id": "n5",
  "operation": "semi_join",
  "left_input": "n1",
  "right_input": "n2",
  "left_on": "folio",
  "right_on": "folio"
}

Groupby nodes must look like:

{
  "id": "n6",
  "operation": "groupby",
  "input": "n5",
  "by": ["folio"],
  "aggregations": [
    {
      "column": "edad",
      "function": "mean",
      "alias": "avg_age"
    }
  ]
}

If a select node contains expressions, replace it with:
1. a valid select node without expressions;
2. a compute node if the schema supports compute.

If compute is not supported by the schema, remove unsupported expressions.

Semantic rules (errors marked [ambiguity] or [quality]):
- Nodes must be listed in dependency order.
- Every column must exist in the node's input. Columns not kept by an earlier
  select or groupby are no longer available.
- After a join where both sides have a column with the same name, refer to it
  by its qualified name <table>.<column> (for example "ii_vlh.ent"). A bare
  name that matches several columns is rejected.
- Aggregation aliases must be unique across the whole plan, must be plain
  identifiers, and must not reuse a table column name or a group key.
- A scalar_filter's scalar_input must end in a groupby with "by": [] so that it
  returns exactly one row.
- Categorical columns (coded answers with value labels) and text columns only
  allow =, !=, in, not_in, grouping, joining and count. Ordering (>, <, sort,
  min, max) and arithmetic (sum, mean) need numeric columns. contains needs a
  text column. Join keys must have the same type.
- Every node must feed into the output node.
- Filter values must occur in the column.
- A limit needs a defined row order: put a sort before it (the order after a
  groupby or a right/outer join is not defined).
- [ambiguity] tie_at_limit: the rows at the cut-off of a sort + limit have the
  same value; change n or sort by another column.
- [quality] empty_answer: the plan returns no rows; relax a filter.
- [quality] constant_metric: a computed column of the answer has the same value
  on every row (often a count over a table with one row per key); drop it or
  compute something that varies.
- [quality] degenerate_count: a count grouped by a table's own row key is always
  1 and is used later; count a table with several rows per key instead.
- [runtime] runtime_error: the compiled pandas code failed; fix the step that
  causes the error.
"""


def build_repair_prompt(
    invalid_query_plan: dict[str, Any],
    validation_error: str,
) -> str:
    return f"""
The following query plan is invalid.

INVALID QUERY PLAN
==================

{json.dumps(invalid_query_plan, indent=2, ensure_ascii=False)}

VALIDATION ERROR
================

{validation_error}

Repair the query plan so that it matches the schema.

Return the COMPLETE repaired query plan, as one JSON object of the form
{{"nodes": [...], "output": "<node id>"}}:
- "nodes" lists EVERY node of the plan, the ones you changed and the ones
  you kept unchanged. Never return only the changed nodes, a single node,
  or a diff.
- Every node id used as an input, and the "output" id, must be defined in
  "nodes".
- "operation" must be one of: {", ".join(OPERATIONS)}. There is no other
  operation (no compute, no derive, no project).
Do not wrap it inside "query_plan".
Do not include the question.
""".strip()


def repair_query_plan_once(
    invalid_query_plan: dict[str, Any],
    validation_error: str,
    client: OpenAI,
    model: str = GENERATION_MODEL,
) -> dict[str, Any]:
    repair_prompt = build_repair_prompt(
        invalid_query_plan=invalid_query_plan,
        validation_error=validation_error,
    )

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": REPAIR_SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": repair_prompt,
            },
        ],
        response_format={"type": "json_object"},
    )

    content = response.choices[0].message.content

    return json.loads(content)


class PlanRepairError(ValueError):
    """No valid plan after all repair attempts. .attempts lists every try."""

    def __init__(self, attempts: list[dict[str, Any]]):
        self.attempts = attempts
        last = attempts[-1]["error"] if attempts else ""
        super().__init__(
            f"No valid query plan after {len(attempts)} attempt(s). Last error:\n{last}"
        )


def _issue_codes(error: Exception) -> list[str]:
    if isinstance(error, PlanSemanticError):
        return [f"{i.category}:{i.code}" for i in error.issues]
    if isinstance(error, ValidationError):
        named = {"required_column_unused"}
        return sorted({f"schema:{e['type']}" if e["type"] in named else "schema:validation_error" for e in error.errors()})
    return ["schema:validation_error"]


def validate_or_repair_query_plan(
    query_plan: dict[str, Any],
    client: OpenAI,
    model: str = GENERATION_MODEL,
    max_repair_attempts: int = 2,
    catalog: TableCatalog | None = None,
    quality_checks: QualityMode = "error",
    execute: bool = False,
    required_columns: list[str] | None = None,
    extra_checks: tuple = (),
):
    """Validate the plan, repairing it with the LLM until it passes.

    required_columns ("table.column", v4): every one must appear in the plan
    (checked by the Pydantic schema). extra_checks: post-execution checks
    f(plan, schema, results) -> list[PlanIssue], e.g. a bias check (v4).


    Checks, in order: the Pydantic schema; then, if a catalog is given, the
    static semantic checks (infer_plan_schema); then, if execute=True, a run
    on the real tables with the post-execution checks (execute_plan). Any
    failure sends the plan and the full error message to the LLM, which
    returns a repaired plan. Python code is never repaired directly.

    Returns a dict with the validated plan, its schema and execution result,
    and "attempts": one entry per plan tried, {"attempt", "ok", "issues",
    "error"}. "n_plans" is the number of plans tried, the last one accepted.
    Raises PlanRepairError (with .attempts) if no plan passes.
    """
    if execute and catalog is None:
        raise ValueError("execute=True needs a catalog with the tables.")

    current_plan = query_plan
    attempts: list[dict[str, Any]] = []

    for attempt in range(max_repair_attempts + 1):
        try:
            validated_plan = validate_query_plan(current_plan, required_columns=required_columns)

            plan_schema = None
            if catalog is not None:
                plan_schema = infer_plan_schema(
                    validated_plan,
                    catalog,
                    quality_checks=quality_checks,
                )

            execution = None
            if execute:
                execution = execute_plan(
                    validated_plan,
                    catalog,
                    schema=plan_schema,
                    quality_checks=quality_checks,
                    extra_checks=extra_checks,
                )

            attempts.append({"attempt": attempt + 1, "ok": True, "issues": [], "error": ""})

            return {
                "validated_plan": validated_plan,
                "plan_schema": plan_schema,
                "execution": execution,
                "repaired_query_plan": current_plan,
                "was_repaired": attempt > 0,
                "repair_attempts": attempt,
                "n_plans": attempt + 1,
                "attempts": attempts,
            }

        except (ValidationError, PlanSemanticError) as e:
            attempts.append({
                "attempt": attempt + 1,
                "ok": False,
                "issues": _issue_codes(e),
                "error": str(e),
            })

            if attempt == max_repair_attempts:
                raise PlanRepairError(attempts) from e

            current_plan = repair_query_plan_once(
                invalid_query_plan=current_plan,
                validation_error=str(e),
                client=client,
                model=model,
            )
