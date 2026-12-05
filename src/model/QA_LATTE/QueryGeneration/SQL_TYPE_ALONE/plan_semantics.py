# plan_semantics.py
#
# Static semantic analysis of a query plan against the real tables.
#
# Guiding principle: the plan P is the single source of truth. The question Q
# is generated from P and the pandas code C is compiled from P, so Q and C only
# match if every step of P has exactly one meaning. infer_plan_schema walks the
# plan in order without executing it, works out the columns (with type and
# lineage) and the row cardinality of every node, and rejects any plan that
# could be read in more than one way or could not be compiled.
#
# Two separate classes of problems are reported:
#
#   ambiguity  P has more than one possible meaning, or none (unknown column,
#              bare name made ambiguous by a join, type-incompatible operation,
#              multi-row scalar branch, ...). Always an error: such a plan
#              cannot be compiled.
#   quality    P is well defined but is unlikely to be a good benchmark item
#              (dead nodes, filters on values that never occur). Controlled by
#              quality_checks = "error" | "warn" | "off".
#
# Column references
# -----------------
# A reference is either bare ("vlh04", "avg_age") or qualified by the source
# table ("ii_vlh.vlh04"). Qualified names are always accepted for raw columns.
# A bare name is accepted only when it designates exactly one column of the
# node's input. When a join brings two columns with the same name together,
# both are renamed to their qualified name in the compiled code (instead of
# pandas' _x/_y suffixes), and later nodes must use the qualified name.
#
# Column kinds
# ------------
#   numeric      numeric dtype and no value labels in the codebook
#   categorical  value labels in the codebook (coded answers such as 1=Yes,
#                3=No, or state codes), or a pandas categorical/bool dtype
#   text         string dtype without value labels (identifiers such as folio)
#
# Ordering (>, >=, <, <=, sort, min, max) and arithmetic (sum, mean) are only
# defined on numeric columns. contains is only defined on text columns.
# Categorical and text columns allow =, !=, in, not_in, grouping, joining and
# count.

from __future__ import annotations

import keyword
import warnings
from dataclasses import dataclass, field
from typing import Any, Literal

import pandas as pd
from pandas.api import types as ptypes

from .query_plan_schema import QueryPlan, validate_query_plan


ColumnKind = Literal["numeric", "categorical", "text"]
Storage = Literal["number", "string"]
Cardinality = Literal["one", "many"]
IssueCategory = Literal["ambiguity", "quality", "runtime"]
QualityMode = Literal["error", "warn", "off"]

ORDERING_OPERATORS = {">", ">=", "<", "<="}
EQUALITY_OPERATORS = {"=", "!="}
MEMBERSHIP_OPERATORS = {"in", "not_in"}
SCALAR_FILTER_OPERATORS = ORDERING_OPERATORS | EQUALITY_OPERATORS
NUMERIC_ONLY_FUNCTIONS = {"sum", "mean", "min", "max"}

# Operators for which "the value never occurs in the column" is checked.
VALUE_PRESENCE_OPERATORS = EQUALITY_OPERATORS | MEMBERSHIP_OPERATORS | {"contains"}

# Operations that keep the number of rows of their single input unchanged
# (limit keeps exactly one row because n >= 1).
ROW_PRESERVING_OPERATIONS = {"select", "sort", "limit"}


# ---------------------------------------------------------------------------
# Columns, tables, issues
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class ColumnInfo:
    """One column of a node's output, with its lineage.

    name             the bare name used to reference it (raw column name or alias)
    physical         the actual pandas column label in the compiled code
    qualified_names  accepted qualified references, e.g. {"ii_vlh.ent"}
    table, source_column   origin of a raw column (None for aggregation aliases)
    function, derived_from, created_by   origin of an aggregation alias
    """

    name: str
    physical: str
    kind: ColumnKind
    storage: Storage
    table: str | None = None
    source_column: str | None = None
    qualified_names: frozenset[str] = frozenset()
    function: str | None = None
    derived_from: ColumnInfo | None = None
    created_by: str | None = None

    @property
    def is_raw(self) -> bool:
        return self.table is not None

    @property
    def qualified_name(self) -> str | None:
        if self.table is None:
            return None
        return f"{self.table}.{self.source_column}"

    def label(self) -> str:
        return self.qualified_name or self.name


def _column_kind(series: pd.Series, codebook_entry: dict[str, Any] | None) -> tuple[ColumnKind, Storage]:
    dtype = series.dtype

    if isinstance(dtype, pd.CategoricalDtype):
        categories = dtype.categories
        storage: Storage = "number" if ptypes.is_numeric_dtype(categories.dtype) else "string"
        return "categorical", storage

    if ptypes.is_bool_dtype(dtype):
        return "categorical", "number"

    storage = "number" if ptypes.is_numeric_dtype(dtype) else "string"

    if codebook_entry and codebook_entry.get("values_label"):
        return "categorical", storage

    return ("numeric" if storage == "number" else "text"), storage


@dataclass
class TableCatalog:
    """The tables a plan may scan, plus their codebooks (column metadata).

    codebooks maps table name -> {column: {"meaning": ..., "values_label": {...}}}
    as in raw_data/<dataset>/codebook_json/*_enriched_with_missing_values.json.
    Columns with "values_label" are categorical.

    metadata maps table name -> TableMetadata (row unit and row key), from
    raw_data/<dataset>/table_metadata.json. Needed to phrase questions.
    """

    tables: dict[str, pd.DataFrame]
    codebooks: dict[str, dict[str, Any]] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)

    def has_table(self, table: str) -> bool:
        return table in self.tables

    def columns(self, table: str) -> list[ColumnInfo]:
        df = self.tables[table]
        codebook = self.codebooks.get(table, {})
        columns = []

        for column in df.columns:
            column = str(column)
            kind, storage = _column_kind(df[column], codebook.get(column))
            columns.append(
                ColumnInfo(
                    name=column,
                    physical=column,
                    kind=kind,
                    storage=storage,
                    table=table,
                    source_column=column,
                    qualified_names=frozenset({f"{table}.{column}"}),
                )
            )

        return columns

    def raw_series(self, table: str, column: str) -> pd.Series:
        return self.tables[table][column]

    def codebook_entry(self, table: str, column: str) -> dict[str, Any]:
        return self.codebooks.get(table, {}).get(column, {})

    def display_name(self, table: str, column: str) -> str | None:
        """The name a question uses for a column, or None if it is ambiguous.

        It is the codebook meaning. When several columns of the same table
        share a meaning, a column with exactly one value label (one option of
        a multi-option question) is named "<meaning>: <label>". Columns that
        are still not unique get None: a question cannot name them.
        """
        return self._display_names(table).get(column)

    def _display_names(self, table: str) -> dict[str, str | None]:
        cache = self.__dict__.setdefault("_display_cache", {})
        if table in cache:
            return cache[table]

        codebook = self.codebooks.get(table, {})
        meanings = {
            str(c): (codebook.get(str(c), {}).get("meaning") or str(c)).strip()
            for c in self.tables[table].columns
        }
        counts: dict[str, int] = {}
        for meaning in meanings.values():
            counts[meaning] = counts.get(meaning, 0) + 1

        names = {}
        for column, meaning in meanings.items():
            labels = codebook.get(column, {}).get("values_label") or {}
            if counts[meaning] > 1 and len(labels) == 1:
                names[column] = f"{meaning}: {next(iter(labels))}"
            else:
                names[column] = meaning

        counts = {}
        for name in names.values():
            counts[name] = counts.get(name, 0) + 1

        cache[table] = {c: (n if counts[n] == 1 else None) for c, n in names.items()}
        return cache[table]

    def same_name_columns(self, table: str, column: str) -> list[str]:
        meaning = (self.codebook_entry(table, column).get("meaning") or column).strip()
        return sorted(
            str(c) for c in self.tables[table].columns
            if str(c) != column
            and (self.codebook_entry(table, str(c)).get("meaning") or str(c)).strip() == meaning
        )


@dataclass(frozen=True)
class PlanIssue:
    category: IssueCategory
    code: str
    node_id: str | None
    operation: str | None
    message: str

    def __str__(self) -> str:
        where = f"{self.node_id} ({self.operation})" if self.node_id else "plan"
        return f"[{self.category}] {self.code} at {where}: {self.message}"


class PlanSemanticError(ValueError):
    """Raised when a plan has ambiguity issues (or quality issues in "error" mode)."""

    def __init__(self, issues: list[PlanIssue]):
        self.issues = list(issues)
        super().__init__(self._format())

    @property
    def ambiguity_issues(self) -> list[PlanIssue]:
        return [i for i in self.issues if i.category == "ambiguity"]

    @property
    def quality_issues(self) -> list[PlanIssue]:
        return [i for i in self.issues if i.category == "quality"]

    @property
    def runtime_issues(self) -> list[PlanIssue]:
        return [i for i in self.issues if i.category == "runtime"]

    def _format(self) -> str:
        parts = ["The query plan was rejected."]

        if self.ambiguity_issues:
            parts.append(
                "Ambiguity errors (the plan has no single well-defined meaning "
                "and cannot be compiled):"
            )
            parts.extend(f"  - {issue}" for issue in self.ambiguity_issues)

        if self.runtime_issues:
            parts.append("Runtime errors (the compiled code failed when executed):")
            parts.extend(f"  - {issue}" for issue in self.runtime_issues)

        if self.quality_issues:
            parts.append(
                "Quality errors (the plan is well defined but is not a good "
                "benchmark item):"
            )
            parts.extend(f"  - {issue}" for issue in self.quality_issues)

        return "\n".join(parts)


class PlanQualityWarning(UserWarning):
    """Emitted for quality issues when quality_checks="warn"."""


# ---------------------------------------------------------------------------
# Inferred schema
# ---------------------------------------------------------------------------

@dataclass
class NodeSchema:
    node_id: str
    operation: str
    columns: list[ColumnInfo]
    cardinality: Cardinality
    # Physical names (and join renames) the compiler must use, keyed by the
    # plan field they come from: "by", "columns", "conditions[0].column",
    # "aggregations[0].column", "left_on", "right_on", "left_rename", ...
    resolved: dict[str, Any] = field(default_factory=dict)

    def column(self, name: str) -> ColumnInfo:
        for column in self.columns:
            if column.name == name or column.physical == name or name in column.qualified_names:
                return column
        raise KeyError(name)


@dataclass
class PlanSchema:
    nodes: dict[str, NodeSchema]
    output: str
    warnings: list[PlanIssue] = field(default_factory=list)

    @property
    def output_schema(self) -> NodeSchema:
        return self.nodes[self.output]


# ---------------------------------------------------------------------------
# Inference
# ---------------------------------------------------------------------------

def _input_fields(node) -> list[tuple[str, str]]:
    fields = []
    for name in ("input", "left_input", "right_input", "scalar_input"):
        value = getattr(node, name, None)
        if value is not None:
            fields.append((name, value))
    return fields


def _ancestors(plan: QueryPlan, node_id: str) -> set[str]:
    by_id = {node.id: node for node in plan.nodes}
    seen: set[str] = set()
    stack = [node_id]

    while stack:
        current = stack.pop()
        for _, parent in _input_fields(by_id[current]):
            if parent not in seen:
                seen.add(parent)
                stack.append(parent)

    seen.discard(node_id)
    return seen


# Operations that keep the row order of one of their inputs (for joins: the
# left input, for inner and left joins, as pandas documents for merge).
ORDER_PRESERVING_OPERATIONS = {"filter", "select", "semi_join", "anti_join", "scalar_filter", "limit"}


def order_source(plan: QueryPlan, node_id: str):
    """Where the row order of a node's output comes from.

    Returns ("sort", sort_node), ("data", scan_node) for the table's own row
    order, or ("none", node) when the order is an implementation detail
    (after a groupby, or a right/outer join).
    """
    by_id = {node.id: node for node in plan.nodes}
    node = by_id[node_id]

    while True:
        if node.operation == "sort":
            return "sort", node
        if node.operation == "scan":
            return "data", node
        if node.operation in ORDER_PRESERVING_OPERATIONS:
            node = by_id[node.left_input if node.operation in {"semi_join", "anti_join"} else node.input]
        elif node.operation == "join" and node.join_type in {"inner", "left"}:
            node = by_id[node.left_input]
        else:
            return "none", node


def _groupby_cardinality(node) -> Cardinality:
    # A groupby with no keys aggregates its whole input into exactly one row.
    return "one" if not node.by else "many"


class _Inference:
    def __init__(self, plan: QueryPlan, catalog: TableCatalog, check_quality: bool):
        self.plan = plan
        self.catalog = catalog
        self.check_quality = check_quality
        self.issues: list[PlanIssue] = []
        self.schemas: dict[str, NodeSchema] = {}
        self.alias_owner: dict[str, str] = {}
        self.degenerate_counts: list = []
        self.position = {node.id: i for i, node in enumerate(plan.nodes)}
        self.raw_column_owner = self._raw_column_owner()

    def _raw_column_owner(self) -> dict[str, str]:
        owner: dict[str, str] = {}
        for node in self.plan.nodes:
            if node.operation == "scan" and self.catalog.has_table(node.table):
                for column in self.catalog.tables[node.table].columns:
                    owner.setdefault(str(column), node.table)
        return owner

    # -- issue helpers -----------------------------------------------------

    def ambiguity(self, node, code: str, message: str) -> None:
        self.issues.append(PlanIssue("ambiguity", code, node.id, node.operation, message))

    def quality(self, node, code: str, message: str) -> None:
        self.issues.append(PlanIssue("quality", code, node.id, node.operation, message))

    def _ambiguity_count(self) -> int:
        return sum(1 for i in self.issues if i.category == "ambiguity")

    # -- column resolution -------------------------------------------------

    def resolve(self, node, ref: str, input_id: str, field_label: str) -> ColumnInfo | None:
        columns = self.schemas[input_id].columns

        if "." in ref:
            matches = [c for c in columns if ref in c.qualified_names]
        else:
            matches = [c for c in columns if c.name == ref]

        if len(matches) == 1:
            column = matches[0]
            if column.is_raw and self.catalog.display_name(column.table, column.source_column) is None:
                others = self.catalog.same_name_columns(column.table, column.source_column)
                meaning = self.catalog.codebook_entry(column.table, column.source_column).get("meaning")
                self.ambiguity(
                    node,
                    "ambiguous_meaning",
                    f"{field_label} '{ref}' cannot be named in a question: its "
                    f"codebook meaning \"{meaning}\" is shared with "
                    f"{', '.join(others)} in {column.table}. Use another column.",
                )
                return None
            return column

        if len(matches) > 1:
            options = sorted(c.label() for c in matches)
            self.ambiguity(
                node,
                "ambiguous_column",
                f"{field_label} '{ref}' is ambiguous in {input_id}: it matches "
                f"{len(matches)} columns ({', '.join(options)}). "
                "Use the qualified name <table>.<column>.",
            )
            return None

        dropped_from = self._earlier_owner(ref, input_id)

        if dropped_from is not None:
            self.ambiguity(
                node,
                "dropped_column",
                f"{field_label} '{ref}' exists in {dropped_from} but is not "
                f"available in {input_id}: an earlier select or groupby did "
                "not keep it.",
            )
        else:
            available = self._available_labels(columns)
            self.ambiguity(
                node,
                "unknown_column",
                f"{field_label} '{ref}' does not exist in {input_id}. "
                f"Available: {available}.",
            )

        return None

    def _earlier_owner(self, ref: str, input_id: str) -> str | None:
        for ancestor in sorted(_ancestors(self.plan, input_id), key=self.position.get):
            schema = self.schemas.get(ancestor)
            if schema is None:
                continue
            for column in schema.columns:
                if column.name == ref or ref in column.qualified_names:
                    return ancestor
        return None

    @staticmethod
    def _available_labels(columns: list[ColumnInfo], limit: int = 30) -> str:
        names = [c.name for c in columns]
        labels = [c.label() if names.count(c.name) > 1 else c.name for c in columns]
        text = ", ".join(labels[:limit])
        if len(labels) > limit:
            text += f", ... ({len(labels) - limit} more)"
        return text

    # -- value / type helpers ---------------------------------------------

    @staticmethod
    def _value_matches_storage(value: Any, column: ColumnInfo) -> bool:
        if column.storage == "number":
            return isinstance(value, (int, float)) and not isinstance(value, bool)
        return isinstance(value, str)

    @staticmethod
    def _kind_text(column: ColumnInfo) -> str:
        if column.kind == "categorical":
            return f"'{column.label()}' is categorical (coded values)"
        if column.kind == "text":
            return f"'{column.label()}' is text"
        return f"'{column.label()}' is numeric"

    def check_condition(self, node, field_label: str, column: ColumnInfo, operator: str, value: Any) -> None:
        storage_word = "a number" if column.storage == "number" else "a string"

        if operator in ORDERING_OPERATORS:
            if column.kind != "numeric":
                self.ambiguity(
                    node,
                    "type_mismatch",
                    f"{field_label}: '{operator}' compares order, which is only "
                    f"defined for numeric columns; {self._kind_text(column)}. "
                    "Use =, !=, in or not_in.",
                )
            elif not self._value_matches_storage(value, column):
                self.ambiguity(
                    node, "type_mismatch",
                    f"{field_label}: value {value!r} must be a number.",
                )

        elif operator in EQUALITY_OPERATORS:
            if not self._value_matches_storage(value, column):
                self.ambiguity(
                    node, "type_mismatch",
                    f"{field_label}: value {value!r} must be {storage_word} to "
                    f"compare with '{column.label()}'.",
                )

        elif operator in MEMBERSHIP_OPERATORS:
            if not isinstance(value, list) or not value:
                self.ambiguity(
                    node, "type_mismatch",
                    f"{field_label}: '{operator}' needs a non-empty list of values.",
                )
            elif not all(self._value_matches_storage(v, column) for v in value):
                self.ambiguity(
                    node, "type_mismatch",
                    f"{field_label}: every value in {value!r} must be "
                    f"{storage_word} to compare with '{column.label()}'.",
                )

        elif operator == "contains":
            if column.kind != "text":
                self.ambiguity(
                    node, "type_mismatch",
                    f"{field_label}: 'contains' is a substring test, only "
                    f"defined for text columns; {self._kind_text(column)}.",
                )
            elif not isinstance(value, str) or not value:
                self.ambiguity(
                    node, "type_mismatch",
                    f"{field_label}: 'contains' needs a non-empty string.",
                )

    def check_value_presence(self, node, field_label: str, column: ColumnInfo, operator: str, value: Any) -> None:
        if not self.check_quality or not column.is_raw or operator not in VALUE_PRESENCE_OPERATORS:
            return

        series = self.catalog.raw_series(column.table, column.source_column)
        values = value if operator in MEMBERSHIP_OPERATORS else [value]
        missing = []

        for v in values:
            if operator == "contains":
                present = series.astype("string").str.contains(v, regex=False, na=False).any()
            else:
                present = series.isin([v]).any()
            if not present:
                missing.append(v)

        if missing:
            labels = self.catalog.codebook_entry(column.table, column.source_column).get("values_label")
            hint = f" Codebook values: {labels}." if labels else ""
            self.quality(
                node,
                "value_not_in_column",
                f"{field_label}: value(s) {missing!r} never occur in "
                f"'{column.label()}', so this filter is empty or has no "
                f"effect.{hint}",
            )

    def check_alias(self, node, alias: str, field_label: str, group_keys: list[ColumnInfo]) -> bool:
        ok = True

        if not alias.isidentifier() or keyword.iskeyword(alias):
            self.ambiguity(
                node, "invalid_alias",
                f"{field_label} '{alias}' must be a plain identifier "
                "(letters, digits, underscores; not starting with a digit).",
            )
            ok = False

        if alias in self.alias_owner:
            self.ambiguity(
                node, "duplicate_alias",
                f"{field_label} '{alias}' is already defined by "
                f"{self.alias_owner[alias]}. Aliases must be unique across "
                "the whole plan.",
            )
            ok = False

        if alias in self.raw_column_owner:
            self.ambiguity(
                node, "alias_clash",
                f"{field_label} '{alias}' is also a column of table "
                f"{self.raw_column_owner[alias]}. Choose a new name.",
            )
            ok = False

        if any(alias == key.name for key in group_keys):
            self.ambiguity(
                node, "alias_clash",
                f"{field_label} '{alias}' clashes with a group key of this node.",
            )
            ok = False

        return ok

    # -- node handlers -----------------------------------------------------

    def run(self) -> None:
        for node in self.plan.nodes:
            if not self._inputs_ready(node):
                continue

            before = self._ambiguity_count()
            schema = getattr(self, f"_infer_{node.operation}")(node)

            if schema is not None and self._ambiguity_count() == before:
                self.schemas[node.id] = schema

        if self.check_quality:
            self._check_unused_nodes()
            self._check_degenerate_counts()

    def _inputs_ready(self, node) -> bool:
        ready = True

        for field_name, input_id in _input_fields(node):
            if self.position[input_id] >= self.position[node.id]:
                self.ambiguity(
                    node, "input_not_yet_defined",
                    f"{field_name} '{input_id}' is used before it is defined. "
                    "Nodes must be listed in dependency order.",
                )
                ready = False
            elif input_id not in self.schemas:
                # The input itself was rejected; its issue is already reported.
                ready = False

        return ready

    def _infer_scan(self, node) -> NodeSchema | None:
        if not self.catalog.has_table(node.table):
            self.ambiguity(
                node, "unknown_table",
                f"table '{node.table}' does not exist. Available: "
                f"{', '.join(sorted(self.catalog.tables))}.",
            )
            return None

        return NodeSchema(node.id, node.operation, self.catalog.columns(node.table), "many")

    def _infer_filter(self, node) -> NodeSchema | None:
        source = self.schemas[node.input]
        resolved = {}

        if not node.conditions:
            self.ambiguity(node, "empty_filter", "a filter needs at least one condition.")

        for i, condition in enumerate(node.conditions):
            label = f"conditions[{i}].column"
            column = self.resolve(node, condition.column, node.input, label)
            if column is None:
                continue
            before = self._ambiguity_count()
            self.check_condition(node, f"conditions[{i}]", column, condition.operator, condition.value)
            if self._ambiguity_count() == before:
                self.check_value_presence(node, f"conditions[{i}]", column, condition.operator, condition.value)
            resolved[label] = column.physical

        return NodeSchema(node.id, node.operation, list(source.columns), "many", resolved)

    def _infer_select(self, node) -> NodeSchema | None:
        source = self.schemas[node.input]
        columns = []

        if not node.columns:
            self.ambiguity(node, "empty_select", "a select needs at least one column.")

        for i, ref in enumerate(node.columns):
            column = self.resolve(node, ref, node.input, f"columns[{i}]")
            if column is None:
                continue
            if any(c.physical == column.physical for c in columns):
                self.ambiguity(node, "duplicate_column", f"column '{ref}' is selected twice.")
                continue
            columns.append(column)

        return NodeSchema(
            node.id, node.operation, columns, source.cardinality,
            {"columns": [c.physical for c in columns]},
        )

    def _infer_groupby(self, node) -> NodeSchema | None:
        keys = []
        resolved: dict[str, Any] = {}

        for i, ref in enumerate(node.by):
            column = self.resolve(node, ref, node.input, f"by[{i}]")
            if column is None:
                continue
            if any(c.physical == column.physical for c in keys):
                self.ambiguity(node, "duplicate_column", f"group key '{ref}' is listed twice.")
                continue
            keys.append(column)

        resolved["by"] = [c.physical for c in keys]

        if not node.aggregations:
            self.ambiguity(node, "empty_aggregations", "a groupby needs at least one aggregation.")

        outputs = []

        for i, aggregation in enumerate(node.aggregations):
            label = f"aggregations[{i}]"
            column = self.resolve(node, aggregation.column, node.input, f"{label}.column")
            alias_ok = self.check_alias(node, aggregation.alias, f"{label}.alias", keys)

            if alias_ok:
                self.alias_owner[aggregation.alias] = node.id

            if column is None:
                continue

            resolved[f"{label}.column"] = column.physical

            if aggregation.function in NUMERIC_ONLY_FUNCTIONS and column.kind != "numeric":
                what = "an order" if aggregation.function in {"min", "max"} else "arithmetic"
                self.ambiguity(
                    node, "type_mismatch",
                    f"{label}: '{aggregation.function}' needs {what}, which is "
                    f"only defined for numeric columns; {self._kind_text(column)}. "
                    "Use count, or group by this column instead.",
                )
                continue

            if aggregation.function == "count" and self.check_quality:
                table = self._one_row_per_key_table(node, keys)
                if table is not None:
                    # Reported at the end, only if the value is actually used.
                    self.degenerate_counts.append((node, label, aggregation, table))

            if aggregation.function in {"count", "sum", "mean"}:
                kind, storage = "numeric", "number"
            else:
                kind, storage = column.kind, column.storage

            outputs.append(
                ColumnInfo(
                    name=aggregation.alias,
                    physical=aggregation.alias,
                    kind=kind,
                    storage=storage,
                    function=aggregation.function,
                    derived_from=column,
                    created_by=node.id,
                )
            )

        return NodeSchema(node.id, node.operation, keys + outputs, _groupby_cardinality(node), resolved)

    def _one_row_per_key_table(self, node, keys: list[ColumnInfo]) -> str | None:
        """Table T if the groupby input still has one row per T's row key and
        the group keys include that key (so every group is a single row)."""
        if not self.catalog.metadata:
            return None
        by_id = {n.id: n for n in self.plan.nodes}
        current = by_id[node.input]
        while current.operation in {"filter", "select", "sort", "limit", "scalar_filter", "semi_join", "anti_join"}:
            current = by_id[current.left_input if current.operation in {"semi_join", "anti_join"} else current.input]
        if current.operation != "scan":
            return None
        meta = self.catalog.metadata.get(current.table)
        if meta is None or len(meta.row_key) != 1:
            return None
        key = f"{current.table}.{meta.row_key[0]}"
        return current.table if any(key in k.qualified_names for k in keys) else None

    def _infer_sort(self, node) -> NodeSchema | None:
        source = self.schemas[node.input]
        column = self.resolve(node, node.by, node.input, "by")

        if column is None:
            return None

        if column.kind != "numeric":
            self.ambiguity(
                node, "type_mismatch",
                f"by: sorting needs an order, which is only defined for numeric "
                f"columns; {self._kind_text(column)}.",
            )

        return NodeSchema(
            node.id, node.operation, list(source.columns), source.cardinality,
            {"by": column.physical},
        )

    def _infer_limit(self, node) -> NodeSchema | None:
        source = self.schemas[node.input]
        kind, origin = order_source(self.plan, node.input)
        if kind == "none":
            self.ambiguity(
                node, "limit_without_order",
                f"the rows of {node.input} have no defined order (it comes from "
                f"{origin.id}, a {origin.operation}), so which {node.n} rows are "
                "kept is not defined by the plan. Add a sort before the limit.",
            )
        return NodeSchema(node.id, node.operation, list(source.columns), source.cardinality)

    def _resolve_join_keys(self, node) -> tuple[ColumnInfo, ColumnInfo] | None:
        left_key = self.resolve(node, node.left_on, node.left_input, "left_on")
        right_key = self.resolve(node, node.right_on, node.right_input, "right_on")

        if left_key is None or right_key is None:
            return None

        if (left_key.kind, left_key.storage) != (right_key.kind, right_key.storage):
            self.ambiguity(
                node, "type_mismatch",
                f"join keys are not comparable: {self._kind_text(left_key)} "
                f"but {self._kind_text(right_key)}.",
            )
            return None

        return left_key, right_key

    def _infer_join(self, node) -> NodeSchema | None:
        keys = self._resolve_join_keys(node)
        if keys is None:
            return None

        left_key, right_key = keys
        left = self.schemas[node.left_input].columns
        right = self.schemas[node.right_input].columns

        # pandas merges left_on/right_on into one column when the labels are equal.
        merged_key = left_key.physical == right_key.physical
        right_kept = [c for c in right if not (merged_key and c.physical == right_key.physical)]

        combined = [("left", c) for c in left] + [("right", c) for c in right_kept]
        name_counts: dict[str, int] = {}
        for _, column in combined:
            name_counts[column.name] = name_counts.get(column.name, 0) + 1

        renames = {"left": {}, "right": {}}
        output: list[ColumnInfo] = []
        failed = False

        for side, column in combined:
            if name_counts[column.name] == 1:
                output.append(column)
                continue

            qualified = column.qualified_name
            if qualified is None:
                self.ambiguity(
                    node, "unresolvable_join_collision",
                    f"column '{column.name}' appears on both sides of the join "
                    "and has no table to qualify it.",
                )
                failed = True
                continue

            if qualified != column.physical:
                renames[side][column.physical] = qualified

            output.append(
                ColumnInfo(
                    name=column.name,
                    physical=qualified,
                    kind=column.kind,
                    storage=column.storage,
                    table=column.table,
                    source_column=column.source_column,
                    qualified_names=column.qualified_names,
                    function=column.function,
                    derived_from=column.derived_from,
                    created_by=column.created_by,
                )
            )

        physical_counts: dict[str, int] = {}
        for column in output:
            physical_counts[column.physical] = physical_counts.get(column.physical, 0) + 1

        duplicates = sorted(p for p, n in physical_counts.items() if n > 1)
        if duplicates:
            self.ambiguity(
                node, "unresolvable_join_collision",
                f"both sides of the join carry {', '.join(duplicates)} from the "
                "same table, so a qualified name cannot tell them apart. Select "
                "the column out of one side before joining.",
            )
            failed = True

        if failed:
            return None

        if merged_key:
            output = [
                ColumnInfo(
                    name=c.name, physical=c.physical, kind=c.kind, storage=c.storage,
                    table=c.table, source_column=c.source_column,
                    qualified_names=c.qualified_names | right_key.qualified_names,
                    function=c.function, derived_from=c.derived_from, created_by=c.created_by,
                )
                if c.physical == left_key.physical else c
                for c in output
            ]

        resolved = {
            "left_rename": renames["left"],
            "right_rename": renames["right"],
            "left_on": renames["left"].get(left_key.physical, left_key.physical),
            "right_on": renames["right"].get(right_key.physical, right_key.physical),
        }

        return NodeSchema(node.id, node.operation, output, "many", resolved)

    def _infer_existence_join(self, node) -> NodeSchema | None:
        keys = self._resolve_join_keys(node)
        if keys is None:
            return None

        left_key, right_key = keys
        return NodeSchema(
            node.id, node.operation, list(self.schemas[node.left_input].columns), "many",
            {"left_on": left_key.physical, "right_on": right_key.physical},
        )

    _infer_semi_join = _infer_existence_join
    _infer_anti_join = _infer_existence_join

    def _infer_scalar_filter(self, node) -> NodeSchema | None:
        source = self.schemas[node.input]
        scalar = self.schemas[node.scalar_input]

        column = self.resolve(node, node.column, node.input, "column")
        scalar_column = self.resolve(node, node.scalar_column, node.scalar_input, "scalar_column")

        if node.operator not in SCALAR_FILTER_OPERATORS:
            self.ambiguity(
                node, "unsupported_operator",
                f"operator '{node.operator}' is not allowed in a scalar_filter; "
                f"use one of {sorted(SCALAR_FILTER_OPERATORS)}.",
            )

        if scalar.cardinality != "one":
            self.ambiguity(
                node, "scalar_branch_not_one_row",
                f"scalar_input '{node.scalar_input}' ({scalar.operation}) can "
                "return several rows. The scalar branch must end in a groupby "
                "with \"by\": [] (optionally followed by select, sort or limit).",
            )

        if column is None or scalar_column is None:
            return None

        if node.operator in ORDERING_OPERATORS:
            for col in (column, scalar_column):
                if col.kind != "numeric":
                    self.ambiguity(
                        node, "type_mismatch",
                        f"'{node.operator}' compares order, which is only defined "
                        f"for numeric columns; {self._kind_text(col)}.",
                    )
        elif (column.kind, column.storage) != (scalar_column.kind, scalar_column.storage):
            self.ambiguity(
                node, "type_mismatch",
                f"cannot compare {self._kind_text(column)} with "
                f"{self._kind_text(scalar_column)}.",
            )

        return NodeSchema(
            node.id, node.operation, list(source.columns), "many",
            {"column": column.physical, "scalar_column": scalar_column.physical},
        )

    # -- quality: counts that are always 1 --------------------------------

    def _check_degenerate_counts(self) -> None:
        """A count grouped by a table's own row key is always 1 (or 0).

        Harmless when it only serves to build one row per entity (e.g. for a
        semi_join), so it is reported only when the value is used: referenced
        by a later node, or part of the answer.
        """
        if not self.degenerate_counts or self.plan.output not in self.schemas:
            return
        referenced = set()
        for schema in self.schemas.values():
            for value in schema.resolved.values():
                if isinstance(value, str):
                    referenced.add(value)
                elif isinstance(value, list):
                    referenced.update(v for v in value if isinstance(v, str))
        answer = {c.physical for c in self.schemas[self.plan.output].columns}

        for node, label, aggregation, table in self.degenerate_counts:
            if aggregation.alias in referenced or aggregation.alias in answer:
                self.quality(
                    node, "degenerate_count",
                    f"{label}: '{aggregation.alias}' counts rows of {node.input}, "
                    f"which has one row per group key of table {table}, so it is "
                    f"always 1 (or 0 when '{aggregation.column}' is missing), and "
                    "the plan uses it. Count rows of a table with several rows "
                    "per key, or drop this value.",
                )

    # -- quality: dead nodes ----------------------------------------------

    def _check_unused_nodes(self) -> None:
        used = _ancestors(self.plan, self.plan.output) | {self.plan.output}

        for node in self.plan.nodes:
            if node.id not in used:
                self.quality(
                    node, "unused_node",
                    f"node {node.id} does not feed into the output node "
                    f"{self.plan.output}, so it has no effect on the answer. "
                    "Remove it or connect it.",
                )


def infer_plan_schema(
    plan: QueryPlan | dict[str, Any],
    catalog: TableCatalog,
    quality_checks: QualityMode = "error",
) -> PlanSchema:
    """Infer every node's columns, lineage and cardinality, or raise.

    Raises PlanSemanticError if there is any ambiguity issue, or any quality
    issue when quality_checks="error". With quality_checks="warn", quality
    issues are emitted as PlanQualityWarning and returned in .warnings.
    """
    if quality_checks not in ("error", "warn", "off"):
        raise ValueError(f"quality_checks must be 'error', 'warn' or 'off', got {quality_checks!r}")

    if isinstance(plan, dict):
        plan = validate_query_plan(plan)

    inference = _Inference(plan, catalog, check_quality=quality_checks != "off")
    inference.run()

    ambiguity = [i for i in inference.issues if i.category == "ambiguity"]
    quality = [i for i in inference.issues if i.category == "quality"]

    if ambiguity or (quality and quality_checks == "error"):
        raise PlanSemanticError(ambiguity + (quality if quality_checks == "error" else []))

    if quality and quality_checks == "warn":
        for issue in quality:
            warnings.warn(str(issue), PlanQualityWarning, stacklevel=2)

    return PlanSchema(
        nodes=inference.schemas,
        output=plan.output,
        warnings=quality if quality_checks == "warn" else [],
    )
