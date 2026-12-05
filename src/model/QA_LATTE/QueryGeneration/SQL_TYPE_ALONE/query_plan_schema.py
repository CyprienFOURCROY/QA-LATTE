# query_plan_schema.py

from typing import Any, Literal, Union, Annotated, Sequence
from pydantic import BaseModel, ConfigDict, Field, ValidationInfo, model_validator
from pydantic_core import PydanticCustomError


Operator = Literal["=", "!=", ">", ">=", "<", "<=", "in", "not_in", "contains"]
JoinType = Literal["inner", "left", "right", "outer"]


class Condition(BaseModel):
    column: str
    operator: Operator
    value: Any


class Aggregation(BaseModel):
    column: str
    function: Literal["sum", "mean", "count", "min", "max"]
    alias: str


class ScanNode(BaseModel):
    id: str
    operation: Literal["scan"]
    table: str


class FilterNode(BaseModel):
    id: str
    operation: Literal["filter"]
    input: str
    conditions: list[Condition]


class SelectNode(BaseModel):
    id: str
    operation: Literal["select"]
    input: str
    columns: list[str]


class JoinNode(BaseModel):
    id: str
    operation: Literal["join"]
    left_input: str
    right_input: str
    left_on: str
    right_on: str
    join_type: JoinType = "inner"


class GroupByNode(BaseModel):
    id: str
    operation: Literal["groupby"]
    input: str
    by: list[str]
    aggregations: list[Aggregation]


class SortNode(BaseModel):
    id: str
    operation: Literal["sort"]
    input: str
    by: str
    ascending: bool = True


class LimitNode(BaseModel):
    id: str
    operation: Literal["limit"]
    input: str
    n: int = Field(gt=0)


class SemiJoinNode(BaseModel):
    id: str
    operation: Literal["semi_join"]
    left_input: str
    right_input: str
    left_on: str
    right_on: str


class AntiJoinNode(BaseModel):
    id: str
    operation: Literal["anti_join"]
    left_input: str
    right_input: str
    left_on: str
    right_on: str


class ScalarFilterNode(BaseModel):
    id: str
    operation: Literal["scalar_filter"]
    input: str
    column: str
    operator: Operator
    scalar_input: str
    scalar_column: str

QueryNode = Annotated[
    Union[
        ScanNode,
        FilterNode,
        SelectNode,
        JoinNode,
        GroupByNode,
        SortNode,
        LimitNode,
        SemiJoinNode,
        AntiJoinNode,
        ScalarFilterNode,
    ],
    Field(discriminator="operation"),
]

class QueryPlan(BaseModel):
    model_config = ConfigDict(extra="forbid")

    nodes: list[QueryNode]
    output: str

    @model_validator(mode="after")
    def validate_graph(self):
        ids = [node.id for node in self.nodes]

        if len(ids) != len(set(ids)):
            raise ValueError("Duplicate node ids found.")

        id_set = set(ids)

        for node in self.nodes:
            if hasattr(node, "input") and node.input not in id_set:
                raise ValueError(f"Unknown input node: {node.input}")

            if hasattr(node, "left_input") and node.left_input not in id_set:
                raise ValueError(f"Unknown left_input node: {node.left_input}")

            if hasattr(node, "right_input") and node.right_input not in id_set:
                raise ValueError(f"Unknown right_input node: {node.right_input}")

            if hasattr(node, "scalar_input") and node.scalar_input not in id_set:
                raise ValueError(f"Unknown scalar_input node: {node.scalar_input}")

        if self.output not in id_set:
            raise ValueError(f"Unknown output node: {self.output}")

        return self

    @model_validator(mode="after")
    def check_required_columns(self, info: ValidationInfo):
        """Columns the generation prompt imposed (v4: one per table shown),
        given as "table.column" in the validation context. Any reference
        counts (filter, groupby key, aggregation, sort, select, join key,
        scalar comparison)."""
        required = (info.context or {}).get("required_columns") if info is not None else None
        missing = missing_required_columns(self, required or [])
        if missing:
            raise PydanticCustomError(
                "required_column_unused",
                "The plan must use every required column at least once (anywhere: filter, groupby key, "
                "aggregation, sort, select, join key or scalar comparison). Missing: {missing}. "
                "Use as many other columns as you want.",
                {"missing": ", ".join(missing)},
            )
        return self


# Node fields that hold column names (bare "col" or qualified "table.col").
COLUMN_FIELDS = {"column", "columns", "by", "left_on", "right_on", "scalar_column"}


def referenced_columns(plan: QueryPlan) -> set[str]:
    """Every column name the plan's nodes refer to, as written."""
    refs: set[str] = set()

    def walk(obj: Any, key: str | None = None) -> None:
        if isinstance(obj, dict):
            for k, v in obj.items():
                walk(v, k)
        elif isinstance(obj, list):
            for v in obj:
                walk(v, key)
        elif isinstance(obj, str) and key in COLUMN_FIELDS:
            refs.add(obj)

    for node in plan.nodes:
        walk(node.model_dump())
    return refs


def missing_required_columns(plan: QueryPlan, required: Sequence[str]) -> list[str]:
    """The "table.column" entries of required that the plan never refers to
    (as "column" or "table.column")."""
    refs = referenced_columns(plan)
    return [r for r in required if r not in refs and r.split(".", 1)[-1] not in refs]


def validate_query_plan(data: dict, required_columns: Sequence[str] | None = None) -> QueryPlan:
    context = {"required_columns": list(required_columns)} if required_columns else None
    return QueryPlan.model_validate(data, context=context)