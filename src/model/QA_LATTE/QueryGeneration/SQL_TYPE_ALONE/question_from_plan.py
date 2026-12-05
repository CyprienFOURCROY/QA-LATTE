# question_from_plan.py
#
# Deterministic question generation: validated plan -> one natural-language
# question equivalent to the plan. Replaces the LLM paraphrase.
#
# The question is a pure function of the plan, the codebooks and the table
# metadata: the same plan always gives the same text.
#
# Equivalence is kept by construction:
#   - every operation has one fixed phrasing;
#   - only steps whose order does not matter are merged into one description
#     (filters, semi/anti joins, many-to-one joins, scalar filters);
#   - a limit followed by any other step closes a scope ("Out of the first 2
#     people ..., ..."), because limit does not commute with what follows;
#   - columns are named by a codebook name that is unique in their table
#     (TableCatalog.display_name); plans using a column without one are
#     rejected by infer_plan_schema.
#
# The question also states the pandas behaviours the plan does not spell out,
# only when they can actually happen on the data:
#   - count / sum / mean / min / max skip missing values;
#   - != and not_in keep rows whose value is missing (NaN != 1 is True);
#   - "don't know" style codes are ordinary values;
#   - groupby leaves out rows whose group key is missing;
#   - an inner join drops rows without a match;
#   - limit without a preceding sort keeps the first rows in data order.
#
# Entities: a column that is, on its own, the row key of some table (folio for
# every one-row-per-household table) identifies that table's row unit. Grouping
# by it gives one group per household, whichever table the rows come from.

from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Any

from .plan_semantics import ColumnInfo, PlanSchema, TableCatalog, infer_plan_schema
from .query_plan_schema import QueryPlan, validate_query_plan


COMPARISON_WORDS = {
    ">": "greater than",
    ">=": "at least",
    "<": "less than",
    "<=": "at most",
    "=": "equal to",
    "!=": "different from",
}
# Comparisons that are False for a missing value, so a filter using them keeps
# only rows where the column has a value.
EXCLUDES_MISSING = {"=", "in", ">", ">=", "<", "<=", "contains"}

# Filters on a count read as "with at least 5 households ..."
COUNT_COMPARISON_WORDS = {
    ">": "more than",
    ">=": "at least",
    "<": "fewer than",
    "<=": "at most",
    "=": "exactly",
}
# Aggregation words. They must differ from the ranking words of sort/top-n
# ("highest"/"lowest"): a max under a descending sort used to read "the
# highest highest ...".
FUNCTION_WORDS = {"sum": "total", "mean": "average", "min": "minimum", "max": "maximum"}


class QuestionCoverageError(ValueError):
    """The question does not ask for every column of the plan's output."""


def _fmt_number(value: Any) -> str:
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def _join_words(items: list[str], conjunction: str = "and") -> str:
    if len(items) <= 1:
        return "".join(items)
    if len(items) == 2:
        return f"{items[0]} {conjunction} {items[1]}"
    return f"{', '.join(items[:-1])}, {conjunction} {items[-1]}"


# ---------------------------------------------------------------------------
# Row descriptions inside the sentence
# ---------------------------------------------------------------------------
#
# A description of a restricted set ("households whose A and whose B") is
# written into the sentence as a structured placeholder, not as text, until
# the whole question is assembled. It records its parts (noun, limit scope,
# one entry per condition) and what stands right before it:
#   det ""   bare noun phrase          "of households whose A"
#   det "the" the caller's "the"       "among the households whose A"
#   det "#"  a number                  "at least 10 households whose A"
# When one description is repeated, the question states it once ("Consider
# the households whose A.") and every occurrence is rewritten from these
# parts with the right form for its position ("these households",
# "10 of these households"); see _Verbalizer._factor. Placeholders may nest
# (a condition can mention another set).

_OPEN, _CLOSE, _FIELD, _MOD = "\x02", "\x03", "\x1f", "\x1e"


@dataclass(frozen=True)
class _Desc:
    det: str
    noun: str
    base: str
    mods: tuple[str, ...]

    def encode(self) -> str:
        return _OPEN + _FIELD.join([self.det, self.noun, self.base, _MOD.join(self.mods)]) + _CLOSE

    def extends(self, other: "_Desc") -> int:
        """0 if self is not a mention of other's rows; 1 if exactly them; 2 if
        them with more conditions ("households whose A and whose B" for
        "households whose A")."""
        if (self.noun, self.base) != (other.noun, other.base):
            return 0
        if self.mods == other.mods:
            return 1
        k = len(other.mods)
        return 2 if k and self.mods[:k] == other.mods and len(self.mods) > k else 0


def _split_top(text: str, sep: str) -> list[str]:
    """Split on sep outside nested placeholders."""
    parts, depth, start = [], 0, 0
    for i, ch in enumerate(text):
        if ch == _OPEN:
            depth += 1
        elif ch == _CLOSE:
            depth -= 1
        elif ch == sep and depth == 0:
            parts.append(text[start:i])
            start = i + 1
    parts.append(text[start:])
    return parts


def _parse(text: str) -> list[str | _Desc]:
    """Text and top-level placeholders, in order."""
    out: list[str | _Desc] = []
    i = 0
    while i < len(text):
        j = text.find(_OPEN, i)
        if j < 0:
            out.append(text[i:])
            break
        if j > i:
            out.append(text[i:j])
        depth, k = 0, j
        while True:
            depth += {_OPEN: 1, _CLOSE: -1}.get(text[k], 0)
            if depth == 0:
                break
            k += 1
        det, noun, base, mods = _split_top(text[j + 1:k], _FIELD)
        out.append(_Desc(det, noun, base, tuple(_split_top(mods, _MOD)) if mods else ()))
        i = k + 1
    return out


def _descs(text: str) -> list[_Desc]:
    """Every placeholder in text, nested ones included."""
    found = []
    for part in _parse(text):
        if isinstance(part, _Desc):
            found.append(part)
            for inner in (part.noun, part.base, *part.mods):
                found.extend(_descs(inner))
    return found


# ---------------------------------------------------------------------------
# Vocabulary: column names, value labels, missing values, entities
# ---------------------------------------------------------------------------

class _Lexicon:
    def __init__(self, catalog: TableCatalog):
        self.catalog = catalog
        # column name -> (singular, plural) when that column alone is the row
        # key of a table (folio -> household).
        self.entity_by_key: dict[str, tuple[str, str]] = {}
        for meta in catalog.metadata.values():
            if len(meta.row_key) == 1:
                self.entity_by_key.setdefault(
                    meta.row_key[0], (meta.row_unit.singular, meta.row_unit.plural)
                )

    def unit(self, table: str) -> tuple[str, str]:
        meta = self.catalog.metadata.get(table)
        if meta is None:
            raise ValueError(
                f"No row unit for table '{table}': add it to table_metadata.json."
            )
        return meta.row_unit.singular, meta.row_unit.plural

    def row_key(self, table: str) -> list[str]:
        return list(self.catalog.metadata[table].row_key)

    def entity_of_key(self, column: ColumnInfo) -> tuple[str, str] | None:
        if column.is_raw:
            return self.entity_by_key.get(column.source_column)
        return None

    def name(self, column: ColumnInfo) -> str:
        name = self.catalog.display_name(column.table, column.source_column)
        if name is None:
            raise ValueError(
                f"Column {column.qualified_name} has no unique codebook name; "
                "infer_plan_schema should have rejected this plan."
            )
        return name

    def quoted(self, column: ColumnInfo) -> str:
        return f'"{self.name(column)}"'

    def is_question(self, column: ColumnInfo) -> bool:
        return column.is_raw and self.name(column).endswith("?")

    def has_coded_answers(self, column: ColumnInfo) -> bool:
        """A survey question answered with codes (Yes/No, Value/DK, 1/8 ...),
        as opposed to an amount, a count or a year: its codebook lists value
        labels, or its name is a question and every recorded value is a
        one-digit code (ii_ah.ah04d1_1 "Value motor car?": 1 or 8, no labels)."""
        if not column.is_raw:
            return False
        if self.labels(column):
            return True
        if not self.is_question(column) or column.storage != "number":
            return False
        values = self.catalog.raw_series(column.table, column.source_column).dropna()
        return bool(len(values)) and bool(values.isin(range(10)).all())

    def labels(self, column: ColumnInfo) -> dict[Any, str]:
        if not column.is_raw:
            return {}
        entry = self.catalog.codebook_entry(column.table, column.source_column)
        labels = {}
        for label, code in (entry.get("values_label") or {}).items():
            if column.storage == "number":
                try:
                    labels[float(code)] = label
                except ValueError:
                    continue
            else:
                labels[code] = label
        return labels

    def value(self, column: ColumnInfo, value: Any) -> str:
        labels = self.labels(column)
        key = float(value) if column.storage == "number" else value
        if key in labels:
            return f'"{labels[key]}"'
        if column.storage == "number":
            return _fmt_number(value)
        return f'"{value}"'

    def has_missing(self, column: ColumnInfo) -> bool:
        if not column.is_raw:
            return False
        return bool(self.catalog.raw_series(column.table, column.source_column).isna().any())


# ---------------------------------------------------------------------------
# Measures (aggregation aliases) and row sets
# ---------------------------------------------------------------------------

@dataclass
class _Measure:
    noun: str   # first full mention, e.g. 'number of households for which ...'
    short: str  # later mentions,    e.g. 'number of such households'
    per: str    # when aggregated again, e.g. 'number of their crime incidents'
    counted: tuple[str, str, str, str] | None = None  # count measures: (full, short, full singular, short singular)
    src: str = ""      # the full phrase of the rows aggregated
    src_plural: str = ""
    ref: str = ""      # self-contained name, used outside the groups that define it:
                       # what is aggregated, its filters and its grouping key, e.g.
                       # 'number of interviewed persons whose "Age" is at least 18 per household'
    owner: str = ""    # id of the groupby node that defines it
    keys: frozenset[str] = frozenset()   # its groups' key (qualified names)
    entity: str | None = None            # its groups' entity, e.g. "household"
    is_count: bool = False
    same: str = ""                       # name at the same grain (defaults to noun)
    aggregated: bool = True              # False: a raw value passed through one row per group
    head: str = ""                       # what the value is, to refer back to it: "average", "number", "value"


@dataclass(frozen=True)
class _Mod:
    """A restriction on a set, in short and full wording."""
    short: str
    full: str
    aliases: frozenset[str] = frozenset()


@dataclass
class _Set:
    kind: str                     # "rows" | "groups" | "one"
    singular: str
    plural: str
    mods: list[_Mod] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    keys: list[frozenset[str]] = field(default_factory=list)  # unique keys (qualified names)
    ordering: list[tuple] = field(default_factory=list)        # ("sort", column, asc) / ("limit", n)
    selected: bool = False
    entity: str | None = None     # groups: singular of the entity they stand for
    qualifier: str = ""           # groups of an entity built from child rows: "with at least one crime incident"
    base: str | None = None       # closed limit scope: "first 2 people (in the original order of the data)"
    not_missing: frozenset[str] = frozenset()  # columns a filter guarantees to be present
    owner: str | None = None      # groupby node whose groups (or single row) these are
    named: frozenset[str] = frozenset()  # groups: output columns the noun itself names (its keys)

    def mod_list(self, full: bool = True, mentioned: frozenset[str] = frozenset()) -> list[str]:
        return [m.short if (not full and m.aliases <= mentioned) else m.full for m in self.mods]

    def mod_text(self, full: bool = True, mentioned: frozenset[str] = frozenset()) -> str:
        return " and ".join(self.mod_list(full, mentioned))

    def phrase(
        self, full: bool = True, mentioned: frozenset[str] = frozenset(), singular: bool = False, det: str = "",
    ) -> str:
        """The set's description. det: what the caller puts right before it
        ("the" is then written by the description itself, "#" for a number);
        see _Desc."""
        noun = self.singular if singular else self.plural
        mods = self.mod_list(full, mentioned)
        if not singular and (mods or self.base):
            return _Desc(det, noun, self.base or "", tuple(mods)).encode()
        the = "the " if det == "the" else ""
        mods_text = " and ".join(mods)
        if self.base:
            return f"{the}{noun}, out of the {self.base}, {mods_text}" if mods else f"{the}{noun} out of the {self.base}"
        return f"{the}{noun} {mods_text}" if mods else f"{the}{noun}"


def _with_key(text: str, per_key: str) -> str:
    """Append "per <key>" unless the text already says it."""
    if not per_key or text.endswith(per_key.strip()):
        return text
    return f"{text}{per_key}"


def _unique(keys: list[frozenset[str]], column: ColumnInfo) -> bool:
    return any(len(k) == 1 and next(iter(k)) in column.qualified_names for k in keys)


class _Verbalizer:
    def __init__(self, plan: QueryPlan, schema: PlanSchema, catalog: TableCatalog,
                 answer_counts: bool = False):
        self.plan = plan
        self.answer_counts = answer_counts
        self.schema = schema
        self.lex = _Lexicon(catalog)
        self.nodes = {node.id: node for node in plan.nodes}
        self.measures: dict[str, _Measure] = {}
        self.sets: dict[str, _Set] = {}
        self.may_be_missing: dict[str, bool] = {}  # alias -> its value can be missing

    # -- helpers -----------------------------------------------------------

    def recorded(self, column: ColumnInfo, source: _Set) -> str:
        """What a count of a column counts: ' with a recorded "X"'. With
        answer_counts (v4 on), for a column with coded answers: ' with an
        answer recorded to "X?"', i.e. that answered, whatever the answer."""
        if self.answer_counts and self.lex.has_coded_answers(column):
            return f" with an answer recorded to {self.owned(column, source)}"
        return f" with a recorded {self.owned(column, source)}"

    def missing(self, column: ColumnInfo, target: _Set | None = None) -> bool:
        """Can this column be missing in the rows of target?"""
        idents = column.qualified_names or frozenset({column.name})
        if target is not None and idents & target.not_missing:
            return False
        if column.is_raw:
            return self.lex.has_missing(column)
        return self.may_be_missing.get(column.name, False)

    def col(self, node_id: str, physical: str) -> ColumnInfo:
        for column in self.schema.nodes[node_id].columns:
            if column.physical == physical:
                return column
        raise KeyError(physical)

    def text(self, column: ColumnInfo, full: bool = False, target: _Set | None = None) -> str:
        """Name of a column. A measure is named in its own words ("number of
        such households") only inside the groups that define it; anywhere
        else it gets its self-contained reference, which says what was
        aggregated, under which filters, and per which key."""
        if column.is_raw:
            return self.lex.quoted(column)
        measure = self.measures[column.name]
        if target is not None and target.owner == measure.owner:
            return measure.noun if full else measure.short
        if self._same_grain(measure, target) and not (measure.is_count and measure.entity):
            # Same households / same states: no "per <key>" needed. A count per
            # entity keeps it ("number of interviewed persons ... per household").
            return measure.same or measure.noun
        return measure.ref

    @staticmethod
    def _same_grain(measure: _Measure, target: _Set | None) -> bool:
        """Is target made of the groups (or entity rows) the measure is per?"""
        if target is None:
            return False
        if measure.entity is not None and target.singular == measure.entity:
            return True
        return bool(measure.keys) and measure.keys in target.keys

    def owned(self, column: ColumnInfo, target: _Set, full: bool = False) -> str:
        """Column name seen from a set of another unit: 'the household's "State"'."""
        if target.kind == "rows" and column.is_raw:
            singular, _ = self.lex.unit(column.table)
            if singular != target.singular:
                return f"the {singular}'s {self.lex.quoted(column)}"
        return self.text(column, full=full, target=target)

    def attach(self, column: ColumnInfo, target: _Set, clause: str) -> str:
        """Prefix a clause about another entity: 'linked to a household for which ...'."""
        if target.kind != "rows" or not column.is_raw:
            return clause
        singular, _ = self.lex.unit(column.table)
        if singular == target.singular:
            return clause
        return f"linked to a {singular} {clause}"

    def condition(self, column: ColumnInfo, operator: str, value: Any, full: bool, target: _Set | None = None) -> str:
        lex = self.lex
        measure = None if column.is_raw else self.measures[column.name]
        own = measure is not None and target is not None and target.owner == measure.owner
        same_grain = measure is not None and not own and self._same_grain(measure, target)

        if (own or same_grain) and measure.counted is not None and operator in COUNT_COMPARISON_WORDS:
            one = value == 1 and operator in {">=", "=", "<="}
            # Outside its own groups, "such" would point to nothing: use the full form.
            counted = measure.counted[(0 if (full or not own) else 1) + (2 if one else 0)]
            amount = "one" if one else _fmt_number(value)
            return f"with {COUNT_COMPARISON_WORDS[operator]} {amount} {counted}"

        if column.is_raw and lex.is_question(column):
            subject = f"for which the answer to {lex.quoted(column)}"
        elif column.is_raw:
            subject = f"whose {lex.quoted(column)}"
        elif not own:
            subject = f"whose {self.text(column, full=True, target=target)}"
        elif full:
            subject = f"for which the {measure.noun}"
        else:
            subject = f"whose {measure.short}"

        if operator in {"=", "in"}:
            values = value if operator == "in" else [value]
            return f"{subject} is {_join_words([lex.value(column, v) for v in values], 'or')}"

        if operator in {"!=", "not_in"}:
            values = value if operator == "not_in" else [value]
            excluded = _join_words([lex.value(column, v) for v in values], "or")
            excluded_keys = {float(v) if column.storage == "number" else v for v in values}
            others = [f'"{label}"' for code, label in lex.labels(column).items() if code not in excluded_keys]
            if self.missing(column, target):
                others.append("missing")
            note = f" (that is, {_join_words(others, 'or')})" if others else ""
            return f"{subject} is not {excluded}{note}"

        if operator == "contains":
            return f'{subject} contains "{value}"'

        return f"{subject} is {COMPARISON_WORDS[operator]} {lex.value(column, value)}"

    # -- limit scopes ------------------------------------------------------

    def _limited(self, s: _Set) -> str:
        """Describe a set whose ordering contains a limit."""
        last = max(i for i, op in enumerate(s.ordering) if op[0] == "limit")
        sorts = [op for op in s.ordering[:last] if op[0] == "sort"]
        n = min(op[1] for op in s.ordering if op[0] == "limit")
        unscoped = replace(s, ordering=[])
        if sorts:
            _, column, ascending = sorts[-1]
            extreme = "lowest" if ascending else "highest"
            count = "" if n == 1 else f"{n} "
            return f"{count}{unscoped.phrase(singular=n == 1, det='#' if count else '')} with the {extreme} {self.text(column, full=True, target=s)}"
        count = "first" if n == 1 else f"first {n}"
        return f"{count} {unscoped.phrase(singular=n == 1, det='#')} (in the original order of the data)"

    def settled(self, s: _Set) -> _Set:
        """Close a limit scope before another step uses this set.

        The rows keep the order they had, so the last sort carries over.
        """
        if not any(op[0] == "limit" for op in s.ordering):
            return s
        sorts = [op for op in s.ordering if op[0] == "sort"]
        return replace(s, mods=[], ordering=sorts[-1:], base=self._limited(s), notes=list(s.notes))

    # -- driver ------------------------------------------------------------

    def run(self) -> str:
        used = self._used_nodes()
        for node in self.plan.nodes:
            if node.id in used:
                getattr(self, f"_{node.operation}")(node)
        question = self._factor(self._question())
        if _OPEN in question or _CLOSE in question:
            raise AssertionError("unrendered row description in the question")
        return question

    def _factor(self, question: str) -> str:
        """Render the row descriptions; state a repeated one once.

        "the number of households whose A, the total X of households whose A"
        becomes "Consider the households whose A. ... the number of these
        households, the total X of these households". Every occurrence names
        the same set, so the meaning is unchanged.

        Works on the descriptions' parts (_Desc), not on the text: each
        occurrence is rewritten for its position ("these households", "10 of
        these households", "these households whose B" for the same rows with
        one more condition), and words around it, such as the "and" between
        two measures, are never touched.
        """
        candidates = []
        for m in self.measures.values():
            parts = _parse(m.src)
            if len(parts) == 1 and isinstance(parts[0], _Desc):
                candidates.append(replace(parts[0], det=""))
        candidates = sorted(set(candidates), key=lambda d: (-len(self._render(d.encode())), self._render(d.encode())))
        mentions = _descs(question)
        for repeated in candidates:
            if sum(1 for d in mentions if d.extends(repeated)) >= 2:
                body = self._render(question, repeated)
                return f"Consider the {self._render(repeated.encode())}. {body}"
        return self._render(question)

    def _render(self, text: str, repeated: _Desc | None = None) -> str:
        """Text with every row description written out; mentions of repeated
        become "these <plural>"."""
        out = []
        for part in _parse(text):
            if isinstance(part, str):
                out.append(part)
                continue
            r = (lambda t: self._render(t, repeated))
            match = part.extends(repeated) if repeated is not None else 0
            if match:
                of = "of " if part.det == "#" else ""
                rest = " and ".join(r(m) for m in part.mods[len(repeated.mods):]) if match == 2 else ""
                out.append(f"{of}these {r(part.noun)}" + (f" {rest}" if rest else ""))
                continue
            the = "the " if part.det == "the" else ""
            noun, mods = r(part.noun), " and ".join(r(m) for m in part.mods)
            if part.base:
                base = r(part.base)
                out.append(f"{the}{noun}, out of the {base}, {mods}" if mods else f"{the}{noun} out of the {base}")
            else:
                out.append(f"{the}{noun} {mods}" if mods else f"{the}{noun}")
        return "".join(out)

    def _used_nodes(self) -> set[str]:
        used, stack = set(), [self.plan.output]
        while stack:
            node_id = stack.pop()
            if node_id in used:
                continue
            used.add(node_id)
            node = self.nodes[node_id]
            for name in ("input", "left_input", "right_input", "scalar_input"):
                parent = getattr(node, name, None)
                if parent is not None:
                    stack.append(parent)
        return used

    # -- scan / filter / select --------------------------------------------

    def _scan(self, node) -> None:
        singular, plural = self.lex.unit(node.table)
        key = frozenset(f"{node.table}.{c}" for c in self.lex.row_key(node.table))
        self.sets[node.id] = _Set("rows", singular, plural, keys=[key])

    def _filter(self, node) -> None:
        source = self.settled(self.sets[node.input])
        resolved = self.schema.nodes[node.id].resolved
        mods = []
        for i, condition in enumerate(node.conditions):
            column = self.col(node.input, resolved[f"conditions[{i}].column"])
            args = (column, condition.operator, condition.value)
            mods.append(_Mod(
                self.attach(column, source, self.condition(*args, full=False, target=source)),
                self.attach(column, source, self.condition(*args, full=True, target=source)),
                frozenset() if column.is_raw else frozenset({column.name}),
            ))
        present = {
            q
            for i, condition in enumerate(node.conditions)
            if condition.operator in EXCLUDES_MISSING
            for column in [self.col(node.input, resolved[f"conditions[{i}].column"])]
            for q in (column.qualified_names or {column.name})
        }
        new = replace(source, mods=source.mods + mods, not_missing=source.not_missing | present)
        if source.kind == "one":
            new.kind = "rows"
        self.sets[node.id] = new

    def _select(self, node) -> None:
        # Columns only: the rows (and any limit scope) are unchanged.
        self.sets[node.id] = replace(self.sets[node.input], selected=True)

    # -- joins -------------------------------------------------------------

    def _join_keys(self, node) -> tuple[ColumnInfo, ColumnInfo]:
        resolved = self.schema.nodes[node.id].resolved

        def original(side: str) -> str:
            key = resolved[f"{side}_on"]
            for before, after in resolved[f"{side}_rename"].items():
                if after == key:
                    return before
            return key

        return (
            self.col(node.left_input, original("left")),
            self.col(node.right_input, original("right")),
        )

    def _no_rows_lost(self, child_key: ColumnInfo, parent_id: str, parent_key: ColumnInfo) -> bool:
        # Rows dropped because of the parent's own restrictions are already
        # stated by its clauses (merged or "linked to a ..."). What is left is
        # whether the parent's source table has every key value the child's
        # source table can have.
        if not (child_key.is_raw and parent_key.is_raw):
            return False
        catalog = self.lex.catalog
        child_values = catalog.raw_series(child_key.table, child_key.source_column)
        parent_values = catalog.raw_series(parent_key.table, parent_key.source_column)
        return bool(child_values.notna().all() and child_values.isin(parent_values).all())

    def _join(self, node) -> None:
        left = self.settled(self.sets[node.left_input])
        right = self.settled(self.sets[node.right_input])
        lk, rk = self._join_keys(node)
        left_unique = _unique(left.keys, lk) or left.kind == "one"
        right_unique = _unique(right.keys, rk) or right.kind == "one"

        if right_unique:
            child, parent, child_key, parent_key, parent_id = left, right, lk, rk, node.right_input
        elif left_unique:
            child, parent, child_key, parent_key, parent_id = right, left, rk, lk, node.left_input
        else:
            child = None

        # pandas keeps the left input's row order for inner and left joins.
        left_sorts = [op for op in left.ordering if op[0] == "sort"]
        kept_order = left_sorts[-1:] if node.join_type in {"inner", "left"} else []

        if child is not None:
            # Rows built on a set of groups still describe those groups, so the
            # groups' own measures keep their short names; the other side's
            # measures get their self-contained reference.
            owner = child.owner if child.kind == "groups" else None
            new = replace(child, kind="rows", selected=False, ordering=kept_order, entity=None, qualifier="", owner=owner)
            if parent.base:
                clause = f"linked to a {parent.singular} out of the {parent.base}"
                new.mods = child.mods + [_Mod(clause, clause)]
            elif parent.kind == "groups" and parent.entity == child.singular:
                # e.g. households joined with "households with at least one incident"
                extra = [_Mod(parent.qualifier, parent.qualifier)] if parent.qualifier else []
                new.mods = child.mods + extra + parent.mods
            elif parent.singular == child.singular:
                new.mods = child.mods + parent.mods
            elif parent.mods:
                new.mods = child.mods + [_Mod(
                    f"linked to a {parent.singular} {parent.mod_text(full=False)}",
                    f"linked to a {parent.singular} {parent.mod_text(full=True)}",
                    frozenset().union(*(m.aliases for m in parent.mods)),
                )]
        else:
            new = _Set(
                "rows",
                f"pair of a {left.singular} and a {right.singular}",
                f"pairs of a {left.singular} and a {right.singular}",
                mods=left.mods + right.mods,
                ordering=kept_order,
            )

        how = node.join_type
        if how != "inner":
            # Only an inner join restricts rows to matches. A left (right) join
            # keeps every row of the left (right) side, so only that side's
            # restrictions apply; an outer join keeps both sides' rows.
            kept = {"left": left, "right": right}.get(how)
            new.mods = list(kept.mods) if kept is not None else []
        new.not_missing = (left.not_missing | right.not_missing) if how == "inner" else (
            left.not_missing if how == "left" else right.not_missing if how == "right" else frozenset()
        )
        if how == "inner":
            lost = child is None or not self._no_rows_lost(child_key, parent_id, parent_key)
            already_said = child is not None and (
                parent.base or (parent.kind == "groups" and parent.entity == child.singular)
            )
            if lost and child is not None and not already_said:
                clause = f"that have a matching {parent.singular}"
                new.mods = new.mods + [_Mod(clause, clause)]
        else:
            # Unmatched rows are kept with no value for the other side's columns.
            def empty(side_id: str) -> str:
                # Example columns of the unmatched side, which the plan need
                # not use: skip those without a unique codebook name (the
                # plan check only rejects columns the plan refers to).
                cols = [
                    c for c in self.schema.nodes[side_id].columns
                    if c.physical not in {lk.physical, rk.physical}
                    and not (c.is_raw and self.lex.catalog.display_name(c.table, c.source_column) is None)
                ]
                names = _join_words([self.text(c) for c in cols[:4]])
                return f", with no value for {names}" if names else ""
            if how == "left":
                note = f"those without a match are kept{empty(node.right_input)}"
            elif how == "right":
                note = f"those without a match are kept{empty(node.left_input)}"
            else:
                note = "rows of both sides without a match are kept, with no value for the other side's columns"
            new.notes = new.notes + [note]

        self.sets[node.id] = new

    def _existence(self, node, negate: bool) -> None:
        left = self.settled(self.sets[node.left_input])
        right = self.settled(self.sets[node.right_input])
        resolved = self.schema.nodes[node.id].resolved
        lk = self.col(node.left_input, resolved["left_on"])
        rk = self.col(node.right_input, resolved["right_on"])
        entity = self.lex.entity_of_key(lk)
        same_key = entity is not None and self.lex.entity_of_key(rk) == entity

        def clause(full: bool) -> str:
            if (same_key and entity[0] == left.singular and right.kind == "rows"
                    and right.singular != left.singular and not right.base):
                such = (" " + right.mod_text(full=full)) if right.mods else ""
                return f"that have {'no' if negate else 'at least one'} {right.singular}{such}"
            if same_key and entity[0] == left.singular and right.singular == left.singular:
                return f"that {'are not' if negate else 'are also'} among {right.phrase(full=True, det='the')}"
            verb = "does not appear" if negate else "appears"
            if right.kind == "groups" and _unique(right.keys, rk):
                return f"whose {self.owned(lk, left)} {verb} among {right.phrase(full=True, det='the')}"
            return (
                f"whose {self.owned(lk, left)} {verb} among the {self.owned(rk, right)} "
                f"values of {right.phrase(full=True, det='the')}"
            )

        if (not negate and same_key and right.kind in {"rows", "groups"}
                and not right.base and not right.qualifier and right.singular == left.singular
                and self._covers(lk, rk)):
            # Same entity on both sides and every left key exists in the right
            # table: keeping the left rows that are among the right ones is
            # just adding the right side's restrictions.
            self.sets[node.id] = replace(
                left, mods=left.mods + right.mods, not_missing=left.not_missing | right.not_missing
            )
            return

        short, full = clause(False), clause(True)
        if negate and self.missing(lk, left):
            extra = f" (including those with a missing {self.owned(lk, left)})"
            short, full = short + extra, full + extra

        self.sets[node.id] = replace(left, mods=left.mods + [_Mod(short, full)])

    def _covers(self, key: ColumnInfo, other: ColumnInfo) -> bool:
        if not (key.is_raw and other.is_raw):
            return False
        catalog = self.lex.catalog
        values = catalog.raw_series(key.table, key.source_column)
        return bool(values.notna().all() and values.isin(catalog.raw_series(other.table, other.source_column)).all())

    def _semi_join(self, node) -> None:
        self._existence(node, negate=False)

    def _anti_join(self, node) -> None:
        self._existence(node, negate=True)

    # -- groupby -----------------------------------------------------------

    def _records(self, column: ColumnInfo, source: _Set) -> str:
        """What the counted rows record, with their filters: 'interviewed
        persons whose "Age Interviewed" is at least 18'."""
        record = None
        if column.is_raw:
            meta = self.lex.catalog.metadata.get(column.table)
            record = getattr(meta, "record_unit", None)
        plural = record.plural if record is not None else f"{source.singular} records"
        mods = source.mod_text(full=True)
        return f"{plural} {mods}" if mods else plural

    def _group_noun(
        self, keys: list[ColumnInfo], source: _Set
    ) -> tuple[str, str, str | None, str, frozenset[str]]:
        """(singular, plural, entity, qualifier, named) for groups made by these
        keys. named: the keys the noun itself gives the value of ("values of
        "State"" names State; "households" names the household ID but not
        another key that is only an attribute of the household)."""
        all_keys = frozenset(k.name for k in keys)
        idents = {q for k in keys for q in k.qualified_names}
        for key in source.keys:
            if key and key <= idents and len(keys) == len(key):
                return source.singular, source.plural, source.singular, "", all_keys

        for key in keys:
            entity = self.lex.entity_of_key(key)
            if entity is None:
                continue
            others = [k for k in keys if k is not key]
            # Other keys must be attributes of that same entity (functionally
            # dependent on its key), e.g. the state of a household.
            if all(k.is_raw and self.lex.unit(k.table)[0] == entity[0] for k in others):
                singular, plural = entity
                named = frozenset({key.name})
                if source.singular == singular:
                    return singular, plural, singular, "", named
                # Groups exist only for parents with at least one such child row.
                qualifier = f"with at least one {source.phrase(full=True, singular=True)}"
                return f"{singular} {qualifier}", f"{plural} {qualifier}", singular, qualifier, named

        # Groups exist only for values that occur among the (restricted) rows.
        among = f" occurring among {source.phrase(full=True)}" if (source.mods or source.base) else ""
        names = [self.owned(k, source) for k in keys]
        if len(names) == 1:
            return f"value of {names[0]}{among}", f"values of {names[0]}{among}", None, "", all_keys
        joined = _join_words(names)
        return f"combination of {joined}{among}", f"combinations of {joined}{among}", None, "", all_keys

    def _groupby(self, node) -> None:
        source = self.settled(self.sets[node.input])
        out = self.schema.nodes[node.id]
        keys = out.columns[: len(node.by)]  # groupby output = keys, then aliases
        src_full = source.phrase(full=True)
        whole = not node.by
        such = "such " if (source.mods or source.base) else ""
        group_singular = None if whole else self._group_noun(keys, source)[0]
        same_entity = group_singular == source.singular
        key_idents = {q for k in keys for q in k.qualified_names}
        # Grouping by the source's own row key: each group is one source row,
        # so min/max/sum/mean of a value is that value.
        one_row_per_group = not whole and any(len(k) == 1 and k <= key_idents for k in source.keys)
        group_entity = None if whole else self._group_noun(keys, source)[2]
        if whole:
            per_key = ""
        elif group_entity is not None:
            per_key = f" per {group_entity}"
        else:
            per_key = " per " + _join_words([self.owned(k, source) for k in keys])

        for aggregation in node.aggregations:
            column = out.column(aggregation.alias).derived_from
            fn = aggregation.function
            missing = self.missing(column, source)
            counted = None
            same = ""
            aggregated = True
            head = "number" if fn == "count" else FUNCTION_WORDS[fn]
            # count is never missing; min/max/mean of only-missing values is.
            # sum is not: pandas sums only-missing values to 0.
            self.may_be_missing[aggregation.alias] = missing and fn in {"min", "max", "mean"}

            if fn == "count" and one_row_per_group:
                # One source row per group (e.g. ii_portad rows grouped by
                # household): say what one row records, and its filters.
                recorded = self.recorded(column, source) if missing else ""
                records = self._records(column, source)
                noun = short = per = f"number of {records}{recorded}"
                ref = _with_key(noun, per_key)
            elif fn == "count":
                recorded = self.recorded(column, source) if missing else ""
                noun = f"{'total ' if whole else ''}number of {src_full}{recorded}"
                short = f"number of {such}{source.plural}{recorded}"
                per = f"number of their {source.plural}{recorded}"
                counted = (
                    f"{source.phrase(full=True, det='#')}{recorded}",
                    f"{such}{source.plural}{recorded}",
                    f"{source.phrase(full=True, singular=True)}{recorded}",
                    f"{such}{source.singular}{recorded}",
                )
                ref = _with_key(f"number of {src_full}{recorded}", per_key)
            elif source.kind == "groups" and not column.is_raw:
                word = FUNCTION_WORDS[fn]
                inner = self.measures[column.name]
                note = " (ignoring missing values)" if missing else ""
                # Groups of an entity: the inner value is per entity, say so
                # ("of the household's total ...", not a total per state).
                inner_per = inner.per
                # (Not for a raw value passed through one row per group.)
                if (
                    source.entity and inner.aggregated and "their " not in inner_per
                    and not inner_per.endswith(f" per {source.entity}")
                ):
                    inner_per = f"{source.entity}'s {inner_per}"
                noun = f"{word}, across {src_full}, of the {inner_per}{note}"
                short = f"{word} {inner.short} per {source.singular}"
                per = noun
                ref = noun if whole else _with_key(noun, per_key)
            elif one_row_per_group and not (fn == "sum" and missing):
                # One row per group: min/max/mean of a value is the value
                # (missing stays missing); so is sum when nothing is missing.
                name = self.owned(column, source)
                noun = f"{name} of {src_full}"
                short = name
                per = name
                # The per-group value is the column itself.
                ref = name
                same = name
                aggregated = not column.is_raw and self.measures[column.name].aggregated
                head = "value"
            else:
                word = FUNCTION_WORDS[fn]
                # pandas skips missing values; for a sum that means they count as 0.
                skip = "missing values count as 0" if fn == "sum" else "ignoring missing values"
                note = f" ({skip})" if missing else ""
                name = self.owned(column, source)
                if same_entity and not whole:
                    # The entity's own rows: "total X", not "total X of households".
                    noun = f"{word} {name}{note}"
                elif whole and (source.mods or source.base):
                    # Parentheses mark where the restrictions of this value end.
                    inner = f"; {skip}" if missing else ""
                    noun = f"{word} {name} (computed over all {src_full}{inner})"
                elif whole:
                    noun = f"{word} {name} over all {src_full}{note}"
                else:
                    noun = f"{word} {name} of {src_full}{note}"
                short = f"{word} {name}"
                per = f"{word} {name}{note}" if same_entity else f"{word} {name} among their {source.plural}{note}"
                if fn == "sum" and missing:
                    short = f"{word} {name} (missing values count as 0)"
                if whole:
                    ref = noun
                elif same_entity:
                    # Rows of the entity itself: no need to restate them.
                    ref = _with_key(f"{word} {name}{note}", per_key)
                    same = f"{word} {name}{note}"
                else:
                    ref = _with_key(noun, per_key)

            self.measures[aggregation.alias] = _Measure(
                noun, short, per, counted, src_full, source.plural, ref=ref, owner=node.id,
                keys=frozenset() if whole else frozenset(q for k in keys for q in sorted(k.qualified_names)[:1]),
                entity=group_entity, is_count=fn == "count", same=same, aggregated=aggregated, head=head,
            )

        notes = [
            f"{source.plural} with a missing {self.owned(k, source)} are left out"
            for k in keys if self.missing(k, source)
        ]

        if whole:
            self.sets[node.id] = _Set("one", "result", "result", notes=notes, owner=node.id)
            return

        singular, plural, entity, qualifier, named = self._group_noun(keys, source)
        group_keys = [frozenset(q for k in keys for q in sorted(k.qualified_names)[:1])]
        if entity is not None:
            # One group per entity: its key column alone identifies a group
            # (the other keys, e.g. the household's state, depend on it).
            for k in keys:
                if self.lex.entity_of_key(k) is not None and self.lex.entity_of_key(k)[0] == entity:
                    group_keys += [frozenset({q}) for q in sorted(k.qualified_names)]
        self.sets[node.id] = _Set(
            "groups", singular, plural, notes=notes,
            mods=list(source.mods) if same_entity else [],
            base=source.base if same_entity else None,
            # groupby drops missing keys
            not_missing=(source.not_missing if same_entity else frozenset())
            | frozenset(q for k in keys for q in k.qualified_names),
            keys=group_keys,
            entity=entity, qualifier=qualifier,
            owner=node.id,
            named=named,
        )

    # -- ordering ----------------------------------------------------------

    def _sort(self, node) -> None:
        source = self.settled(self.sets[node.input])
        column = self.col(node.id, self.schema.nodes[node.id].resolved["by"])
        self.sets[node.id] = replace(source, ordering=source.ordering + [("sort", column, node.ascending)])

    def _limit(self, node) -> None:
        source = self.settled(self.sets[node.input])
        self.sets[node.id] = replace(source, ordering=source.ordering + [("limit", node.n)])

    # -- scalar_filter -----------------------------------------------------

    def _scalar_filter(self, node) -> None:
        source = self.settled(self.sets[node.input])
        resolved = self.schema.nodes[node.id].resolved
        column = self.col(node.input, resolved["column"])
        scalar = self.col(node.scalar_input, resolved["scalar_column"])
        word = COMPARISON_WORDS[node.operator]
        scalar_text = self.text(scalar, full=True, target=self.sets[node.scalar_input])
        if not scalar.is_raw:
            scalar_text = self._scalar_scope(node, scalar, scalar_text)
        scalar_text = scalar_text if scalar.is_raw else f"the {scalar_text}"

        clause = self.attach(column, source, f"whose {self.text(column, target=source)} is {word} {scalar_text}")
        present = column.qualified_names or frozenset({column.name})
        self.sets[node.id] = replace(
            source, mods=source.mods + [_Mod(clause, clause)], not_missing=source.not_missing | present
        )

    def _scalar_scope(self, node, scalar: ColumnInfo, text: str) -> str:
        """Say when the scalar is computed before a filter of the filtered set.

        E.g. HAVING: n9 = filter(n8, count >= 5), n10 = mean over n8,
        n11 = scalar_filter(n9, count > n10). "with at least 5 ... and greater
        than the average" reads as if the average were taken after the
        ">= 5" filter; it is not.
        """
        measure = self.measures[scalar.name]
        whole = self.nodes.get(measure.owner)
        if whole is None or whole.operation != "groupby" or whole.by:
            return text
        base = whole.input
        # Walk from the filtered set back to the scalar's input through steps
        # that keep the same rows' identity, collecting the filters on the way.
        # If the path goes through other steps (e.g. joins with tables of the
        # same rows), compare the two sets instead: same rows, and the
        # compared set keeps every condition of the scalar's set and adds some.
        skipped, current, direct = [], node.input, True
        while current != base:
            step = self.nodes[current]
            if step.operation in {"filter", "scalar_filter"}:
                skipped.append(current)
            elif step.operation not in {"sort", "select"}:
                direct = False
                break
            current = step.input
        before = self.sets[base].mods
        if direct:
            if not skipped:
                return text
            after = self.sets[skipped[0]].mods
        else:
            compared, scope_set = self.sets[node.input], self.sets[base]
            # Only when the scalar's set is itself restricted: "over all
            # households" is already clear, "over all these households" is not.
            if (not before or compared.plural != scope_set.plural or compared.base != scope_set.base
                    or scope_set.ordering or any(m not in compared.mods for m in before)):
                return text
            after = compared.mods
        conditions = [m.short for m in after if m not in before]
        if not direct and conditions:
            label = f"before keeping only those {_join_words(conditions)}"
            if f"(computed over all {measure.src}" in text:
                return text.replace(f"computed over all {measure.src}", f"computed over all {measure.src}, {label}", 1)
            return f"{text} (computed over all {measure.src}, {label})"
        if not conditions:
            return text
        label = _join_words([f'"{c}"' for c in conditions])
        condition = "condition" if len(conditions) == 1 else "conditions"
        scope = f"computed over all {measure.src} (before applying the {label} {condition})"
        if f", across {measure.src}," in text:
            return text.replace(f", across {measure.src},", f", {scope},", 1)
        if f"(computed over all {measure.src}" in text:
            # Already parenthesised: "(computed over all X, before applying ...)".
            return text.replace(
                f"computed over all {measure.src}",
                f"computed over all {measure.src}, before applying the {label} {condition}",
                1,
            )
        return f"{text} ({scope})"

    # -- the question ------------------------------------------------------

    def _question(self) -> str:
        """The question for the plan's output, then the check that it asks
        for every output column (_check_coverage)."""
        self.asked: set[str] = set()
        question = self._sentence()
        self._check_coverage()
        return question

    def ask(self, column: ColumnInfo, full: bool, target: _Set) -> str:
        """Name an output column in the part of the sentence that asks for it."""
        self.asked.add(column.name)
        return self.text(column, full=full, target=target)

    def _check_coverage(self) -> None:
        """Every output column must be asked for: the answer is graded against
        all of them. Tracked while the sentence is built, not read back from it."""
        missing = [c.name for c in self.schema.output_schema.columns if c.name not in self.asked]
        if missing:
            raise QuestionCoverageError(
                f"the question does not ask for output column(s) {missing} of node "
                f"{self.plan.output!r}; every output column must be requested"
            )

    def _sentence(self) -> str:
        final = self.sets[self.plan.output]
        columns = list(self.schema.output_schema.columns)
        measures = [c for c in columns if not c.is_raw]
        notes = f" ({'; '.join(final.notes)})" if final.notes else ""
        scope = f"Out of the {final.base}, " if final.base else ""

        if final.kind == "one":
            nouns = _join_words([f"the {self.ask(m, True, final)}" for m in measures])
            return f"{scope}{'w' if scope else 'W'}hat is {nouns}?{notes}"

        # After settled(), the final ordering holds at most one limit, possibly
        # preceded by sorts (a "top n") and never followed by anything.
        limits = [op for op in final.ordering if op[0] == "limit"]
        sorts = [op for op in final.ordering if op[0] == "sort"]
        n = limits[0][1] if limits else None
        top = sorts[-1] if (limits and sorts) else None

        def direction(op) -> str:
            _, column, ascending = op
            way = "lowest to the highest" if ascending else "highest to the lowest"
            return f"from the {way} {self.owned(column, final)}"

        def start(text: str) -> str:
            return f"{scope}{text[0].lower()}{text[1:]}" if scope else text

        if final.kind == "groups":
            # The group noun gives the value of its keys ("values of "State"").
            self.asked |= final.named
            mentioned = frozenset(m.name for m in measures)
            if top:
                _, sort_col, ascending = top
                extreme = "lowest" if ascending else "highest"
                plain = replace(final, base=None)
                which = (
                    f"Which {plain.phrase(full=True, singular=True)} has" if n == 1
                    else f"Which {n} {plain.phrase(full=True, det='#')} have"
                )
                sentences = [start(f"{which} the {extreme} {self.text(sort_col, full=True, target=final)}?{notes}")]
                # "have the highest X" ranks by X but does not ask for its value:
                # when X is an output column, ask for it by referring back to it
                # ("that average"), then the other measures as before.
                ranked = [m for m in measures if m.name == sort_col.name]
                others = [m for m in measures if m.name != sort_col.name]
                others_text = _join_words([self.ask(m, True, final) for m in others])
                if ranked:
                    self.asked.add(ranked[0].name)
                    that = f"that {self.measures[ranked[0].name].head}"
                    given = f"{that}, and the {others_text}" if others else that
                    sentences.append(f"For each, also give {given}.")
                elif others:
                    sentences.append(f"For each, also give the {others_text}.")
                return " ".join(sentences)

            nouns = _join_words([f"the {self.ask(m, True, final)}" for m in measures])
            sentences = [start(f"For each {final.singular}{notes}, what is {nouns}?")]
            if final.mods:
                sentences.append(f"Only include those {final.mod_text(full=False, mentioned=mentioned)}.")
            if sorts:
                sentences.append(f"List them {direction(sorts[-1])}.")
            if limits:
                sentences.append(f"Keep only the first {n} in the original order of the data.")
            return " ".join(sentences)

        # rows
        plain = replace(final, base=None)
        mods = plain.mod_text(full=True)
        if scope:
            # Inside "Out of the ..., " the rows are referred to as those/them.
            the_phrase = f"those {mods}" if mods else "them"
            one = f"one of those {mods}" if mods else "one of them"
            some = (lambda k: f"{k} of those {mods}" if mods else f"{k} of them")
        else:
            the_phrase = plain.phrase(full=True, det="the")
            one = plain.phrase(full=True, singular=True)
            some = (lambda k: f"{k} {plain.phrase(full=True, det='#')}")
        if top:
            _, sort_col, ascending = top
            extreme = "lowest" if ascending else "highest"
            which = f"Which {one} has" if n == 1 else f"Which {some(n)} have"
            head = start(f"{which} the {extreme} {self.text(sort_col, full=True, target=final)}{notes}?")
        elif limits:
            target = f"first {one}" if n == 1 else f"first {some(n)}"
            head = start(f"List the {target}, in the original order of the data{notes}.")
        elif sorts:
            head = start(f"List {the_phrase}, {direction(sorts[-1])}{notes}.")
        else:
            head = start(f"List {the_phrase}{notes}.")

        if not final.selected:
            # Every column of the rows is asked for.
            self.asked |= {c.name for c in columns}
            return f"{head} Give all their recorded information."
        for c in columns:
            self.asked.add(c.name)
        names = _join_words([self.owned(c, final, full=True) for c in columns])
        return f"{head} For each, give {names}."


def verbalize_plan(
    plan: QueryPlan | dict[str, Any],
    catalog: TableCatalog,
    schema: PlanSchema | None = None,
    answer_counts: bool = False,
) -> str:
    """Generate the natural-language question equivalent to a validated plan.

    catalog must carry the codebooks and table metadata (row units).
    answer_counts (v4 on, see the version's QUESTION_OPTIONS): a count of a
    column with coded answers says "with an answer recorded to "X?"" instead
    of "with a recorded "X?"" (which models read as "X is Yes").
    """
    if isinstance(plan, dict):
        plan = validate_query_plan(plan)
    if schema is None:
        schema = infer_plan_schema(plan, catalog, quality_checks="off")

    return _Verbalizer(plan, schema, catalog, answer_counts).run()
