"""Step 2 of the fork: static semantic validation of plans (plan_semantics.py).

One test per error type on toy tables, plus the compiler's runtime safety net
for scalar_filter and the LLM repair loop wiring.

Run from the repo root:
    python3 -m unittest discover -s tests
"""

import json
import sys
import unittest
import warnings
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.model.QA_LATTE.QueryGeneration.SQL_TYPE_ALONE import (  # noqa: E402
    PlanQualityWarning,
    PlanSemanticError,
    TableCatalog,
    compile_query_plan,
    infer_plan_schema,
    validate_or_repair_query_plan,
)
from src.model.QA_LATTE.QueryGeneration.SQL_TYPE_ALONE import (  # noqa: E402
    plan_semantics,
)


STATE_LABELS = {"North": "1", "South": "2"}


def toy_tables() -> dict[str, pd.DataFrame]:
    return {
        # one row per person; state is a coded (categorical) answer
        "people": pd.DataFrame(
            {
                "person_id": ["p1", "p2", "p3", "p4"],
                "household_id": [1, 1, 2, 3],
                "age": [40.0, 10.0, 30.0, 70.0],
                "state": [1.0, 1.0, 2.0, 2.0],
                "name": ["Ana", "Ben", "Carla", "Dan"],
            }
        ),
        # one row per household
        "households": pd.DataFrame(
            {
                "household_id": [1, 2, 3],
                "state": [1.0, 2.0, 2.0],
                "income": [100.0, 300.0, 200.0],
            }
        ),
    }


def toy_catalog() -> TableCatalog:
    return TableCatalog(
        tables=toy_tables(),
        codebooks={
            "people": {"state": {"meaning": "State", "values_label": STATE_LABELS}},
            "households": {"state": {"meaning": "State", "values_label": STATE_LABELS}},
        },
    )


def scan(node_id, table):
    return {"id": node_id, "operation": "scan", "table": table}


def filter_node(node_id, input_id, column, operator, value):
    return {
        "id": node_id,
        "operation": "filter",
        "input": input_id,
        "conditions": [{"column": column, "operator": operator, "value": value}],
    }


def groupby(node_id, input_id, by, column, function, alias):
    return {
        "id": node_id,
        "operation": "groupby",
        "input": input_id,
        "by": by,
        "aggregations": [{"column": column, "function": function, "alias": alias}],
    }


def join(node_id, left, right, left_on="household_id", right_on="household_id"):
    return {
        "id": node_id,
        "operation": "join",
        "left_input": left,
        "right_input": right,
        "left_on": left_on,
        "right_on": right_on,
        "join_type": "inner",
    }


def plan(*nodes, output=None):
    return {"nodes": list(nodes), "output": output or nodes[-1]["id"]}


class SemanticTestCase(unittest.TestCase):
    def assertRejected(self, query_plan, code, category="ambiguity", quality_checks="error"):
        with self.assertRaises(PlanSemanticError) as ctx:
            infer_plan_schema(query_plan, toy_catalog(), quality_checks=quality_checks)

        issues = [(i.category, i.code) for i in ctx.exception.issues]
        self.assertIn((category, code), issues, msg=str(ctx.exception))
        return ctx.exception

    def run_plan(self, query_plan) -> pd.DataFrame:
        code = compile_query_plan(query_plan, toy_catalog())
        namespace = {}
        exec(code, namespace)
        return namespace["run_query"](toy_tables())


# ---------------------------------------------------------------------------
# Ambiguity: references
# ---------------------------------------------------------------------------

class ReferenceTest(SemanticTestCase):
    def test_unknown_table(self):
        self.assertRejected(plan(scan("n1", "pets")), "unknown_table")

    def test_unknown_column(self):
        error = self.assertRejected(
            plan(scan("n1", "people"), filter_node("n2", "n1", "height", ">", 1)),
            "unknown_column",
        )
        self.assertIn("Available:", str(error))

    def test_column_dropped_by_earlier_select(self):
        self.assertRejected(
            plan(
                scan("n1", "people"),
                {"id": "n2", "operation": "select", "input": "n1", "columns": ["household_id"]},
                filter_node("n3", "n2", "age", ">", 18),
            ),
            "dropped_column",
        )

    def test_column_dropped_by_earlier_groupby(self):
        self.assertRejected(
            plan(
                scan("n1", "people"),
                groupby("n2", "n1", ["household_id"], "age", "max", "oldest_age"),
                filter_node("n3", "n2", "age", ">", 18),
            ),
            "dropped_column",
        )

    def test_input_used_before_defined(self):
        self.assertRejected(
            plan(
                filter_node("n1", "n2", "age", ">", 18),
                scan("n2", "people"),
                output="n1",
            ),
            "input_not_yet_defined",
        )


# ---------------------------------------------------------------------------
# Ambiguity: joins and qualified names
# ---------------------------------------------------------------------------

class JoinQualifiedNameTest(SemanticTestCase):
    def joined(self, *extra):
        return plan(
            scan("n1", "people"),
            scan("n2", "households"),
            join("n3", "n1", "n2"),
            *extra,
        )

    def test_bare_name_made_ambiguous_by_join_is_rejected(self):
        error = self.assertRejected(
            self.joined(filter_node("n4", "n3", "state", "=", 1)),
            "ambiguous_column",
        )
        self.assertIn("people.state", str(error))
        self.assertIn("households.state", str(error))

    def test_qualified_name_resolves_and_compiles_without_suffixes(self):
        query_plan = self.joined(filter_node("n4", "n3", "households.state", "=", 2))

        code = compile_query_plan(query_plan, toy_catalog())
        self.assertNotIn("_x", code)
        self.assertIn("'households.state'", code)

        result = self.run_plan(query_plan)
        self.assertIn("people.state", result.columns)
        self.assertIn("households.state", result.columns)
        self.assertEqual(sorted(result["person_id"]), ["p3", "p4"])

    def test_same_name_join_key_is_one_column_reachable_from_both_tables(self):
        schema = infer_plan_schema(self.joined(), toy_catalog())
        key = schema.nodes["n3"].column("households.household_id")
        self.assertEqual(key.physical, "household_id")
        self.assertIn("people.household_id", key.qualified_names)

        result = self.run_plan(self.joined())
        self.assertEqual(list(result.columns).count("household_id"), 1)

    def test_unique_bare_name_stays_valid_after_join(self):
        schema = infer_plan_schema(
            self.joined(filter_node("n4", "n3", "income", ">", 150)), toy_catalog()
        )
        self.assertIn("income", [c.name for c in schema.output_schema.columns])

    def test_self_join_collision_cannot_be_qualified(self):
        self.assertRejected(
            plan(scan("n1", "people"), scan("n2", "people"), join("n3", "n1", "n2")),
            "unresolvable_join_collision",
        )


# ---------------------------------------------------------------------------
# Ambiguity: aliases
# ---------------------------------------------------------------------------

class AliasTest(SemanticTestCase):
    def test_alias_must_be_unique_across_the_plan(self):
        self.assertRejected(
            plan(
                scan("n1", "people"),
                groupby("n2", "n1", ["household_id"], "age", "max", "value"),
                groupby("n3", "n2", [], "value", "mean", "value"),
            ),
            "duplicate_alias",
        )

    def test_alias_must_not_reuse_a_table_column_name(self):
        self.assertRejected(
            plan(scan("n1", "people"), groupby("n2", "n1", ["household_id"], "age", "max", "age")),
            "alias_clash",
        )

    def test_alias_must_not_clash_with_a_group_key(self):
        # n_people is not a table column, so only the group-key rule applies
        # (besides uniqueness, which also fires for a reused alias).
        error = self.assertRejected(
            plan(
                scan("n1", "people"),
                groupby("n2", "n1", ["household_id"], "person_id", "count", "n_people"),
                groupby("n3", "n2", ["n_people"], "household_id", "count", "n_people"),
            ),
            "alias_clash",
        )
        self.assertIn("group key", str(error))

    def test_alias_must_be_an_identifier(self):
        self.assertRejected(
            plan(scan("n1", "people"), groupby("n2", "n1", [], "age", "mean", "avg age")),
            "invalid_alias",
        )


# ---------------------------------------------------------------------------
# Ambiguity: scalar_filter cardinality
# ---------------------------------------------------------------------------

def scalar_filter_plan(scalar_by):
    return plan(
        scan("n1", "people"),
        groupby("n2", "n1", scalar_by, "age", "mean", "avg_age"),
        {
            "id": "n3",
            "operation": "scalar_filter",
            "input": "n1",
            "column": "age",
            "operator": ">",
            "scalar_input": "n2",
            "scalar_column": "avg_age",
        },
    )


class ScalarFilterTest(SemanticTestCase):
    def test_one_row_branch_is_accepted_and_runs(self):
        schema = infer_plan_schema(scalar_filter_plan([]), toy_catalog())
        self.assertEqual(schema.nodes["n2"].cardinality, "one")

        result = self.run_plan(scalar_filter_plan([]))  # mean age = 37.5
        self.assertEqual(sorted(result["person_id"]), ["p1", "p4"])

    def test_multi_row_branch_is_rejected_statically(self):
        self.assertRejected(scalar_filter_plan(["state"]), "scalar_branch_not_one_row")

    def test_cardinality_survives_select_but_not_filter(self):
        base = scalar_filter_plan([])
        base["nodes"].insert(2, filter_node("n2b", "n2", "avg_age", ">", 0))
        base["nodes"][3]["scalar_input"] = "n2b"
        self.assertRejected(base, "scalar_branch_not_one_row")

    def test_membership_operator_not_allowed(self):
        query_plan = scalar_filter_plan([])
        query_plan["nodes"][2]["operator"] = "in"
        self.assertRejected(query_plan, "unsupported_operator")

    def test_compiler_raises_on_multi_row_branch(self):
        # Simulate a validation miss: pretend a keyed groupby returns one row.
        with mock.patch.object(plan_semantics, "_groupby_cardinality", return_value="one"):
            code = compile_query_plan(scalar_filter_plan(["state"]), toy_catalog())

        self.assertNotIn("iloc[0]", code)
        namespace = {}
        exec(code, namespace)

        with self.assertRaisesRegex(ValueError, "must return exactly one row, got 2"):
            namespace["run_query"](toy_tables())


# ---------------------------------------------------------------------------
# Ambiguity: types
# ---------------------------------------------------------------------------

class TypeTest(SemanticTestCase):
    def test_kinds_come_from_dtype_and_codebook(self):
        columns = {c.name: c.kind for c in toy_catalog().columns("people")}
        self.assertEqual(
            columns,
            {
                "person_id": "text",
                "household_id": "numeric",
                "age": "numeric",
                "state": "categorical",
                "name": "text",
            },
        )

    def test_mean_on_categorical_codes(self):
        self.assertRejected(
            plan(scan("n1", "people"), groupby("n2", "n1", [], "state", "mean", "avg_state")),
            "type_mismatch",
        )

    def test_sum_on_text(self):
        self.assertRejected(
            plan(scan("n1", "people"), groupby("n2", "n1", [], "name", "sum", "all_names")),
            "type_mismatch",
        )

    def test_min_on_categorical(self):
        self.assertRejected(
            plan(scan("n1", "people"), groupby("n2", "n1", ["household_id"], "state", "min", "first_state")),
            "type_mismatch",
        )

    def test_count_on_categorical_is_allowed(self):
        infer_plan_schema(
            plan(scan("n1", "people"), groupby("n2", "n1", ["state"], "person_id", "count", "n_people")),
            toy_catalog(),
        )

    def test_ordering_comparison_on_categorical(self):
        self.assertRejected(
            plan(scan("n1", "people"), filter_node("n2", "n1", "state", ">", 1)),
            "type_mismatch",
        )

    def test_sort_on_categorical(self):
        self.assertRejected(
            plan(
                scan("n1", "people"),
                {"id": "n2", "operation": "sort", "input": "n1", "by": "state", "ascending": True},
            ),
            "type_mismatch",
        )

    def test_contains_on_number(self):
        self.assertRejected(
            plan(scan("n1", "people"), filter_node("n2", "n1", "age", "contains", "4")),
            "type_mismatch",
        )

    def test_value_type_must_match_column_storage(self):
        self.assertRejected(
            plan(scan("n1", "people"), filter_node("n2", "n1", "state", "=", "North")),
            "type_mismatch",
        )

    def test_join_keys_must_have_the_same_type(self):
        self.assertRejected(
            plan(
                scan("n1", "people"),
                scan("n2", "households"),
                join("n3", "n1", "n2", left_on="name", right_on="household_id"),
            ),
            "type_mismatch",
        )


# ---------------------------------------------------------------------------
# Quality (separate category, switchable to warnings)
# ---------------------------------------------------------------------------

class QualityTest(SemanticTestCase):
    unused = plan(
        scan("n1", "people"),
        scan("n2", "households"),
        filter_node("n3", "n1", "age", ">", 18),
        output="n3",
    )
    absent_value = plan(scan("n1", "people"), filter_node("n2", "n1", "state", "=", 9))

    def test_unused_node(self):
        error = self.assertRejected(self.unused, "unused_node", category="quality")
        self.assertEqual(error.ambiguity_issues, [])
        self.assertIn("Quality errors", str(error))
        self.assertNotIn("Ambiguity errors", str(error))

    def test_value_never_in_column(self):
        error = self.assertRejected(self.absent_value, "value_not_in_column", category="quality")
        self.assertIn("Codebook values", str(error))

    def test_contains_substring_never_in_column(self):
        self.assertRejected(
            plan(scan("n1", "people"), filter_node("n2", "n1", "name", "contains", "Zoe")),
            "value_not_in_column",
            category="quality",
        )

    def test_quality_can_be_downgraded_to_warnings(self):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            schema = infer_plan_schema(self.unused, toy_catalog(), quality_checks="warn")

        self.assertEqual([i.code for i in schema.warnings], ["unused_node"])
        self.assertTrue(any(issubclass(w.category, PlanQualityWarning) for w in caught))

        schema = infer_plan_schema(self.absent_value, toy_catalog(), quality_checks="off")
        self.assertEqual(schema.warnings, [])

    def test_ambiguity_and_quality_are_reported_in_separate_sections(self):
        query_plan = plan(
            scan("n1", "people"),
            scan("n2", "households"),
            filter_node("n3", "n1", "state", ">", 1),
            output="n3",
        )
        error = self.assertRejected(query_plan, "type_mismatch")
        self.assertEqual([i.code for i in error.quality_issues], ["unused_node"])
        text = str(error)
        self.assertLess(text.index("Ambiguity errors"), text.index("Quality errors"))

    def test_compiler_does_not_enforce_quality(self):
        compile_query_plan(self.unused, toy_catalog())


# ---------------------------------------------------------------------------
# Lineage (used by the rule-based question generator in step 3)
# ---------------------------------------------------------------------------

class LineageTest(SemanticTestCase):
    def test_nested_alias_traces_back_to_raw_column(self):
        schema = infer_plan_schema(
            plan(
                scan("n1", "people"),
                groupby("n2", "n1", ["household_id"], "age", "max", "oldest_age"),
                groupby("n3", "n2", [], "oldest_age", "mean", "avg_oldest_age"),
            ),
            toy_catalog(),
        )
        outer = schema.output_schema.column("avg_oldest_age")
        self.assertEqual((outer.function, outer.created_by), ("mean", "n3"))
        inner = outer.derived_from
        self.assertEqual((inner.name, inner.function, inner.created_by), ("oldest_age", "max", "n2"))
        self.assertEqual(inner.derived_from.qualified_name, "people.age")
        self.assertEqual(schema.output_schema.cardinality, "one")


# ---------------------------------------------------------------------------
# Repair loop wiring
# ---------------------------------------------------------------------------

class RepairLoopTest(unittest.TestCase):
    def test_semantic_errors_go_through_llm_repair(self):
        broken = plan(scan("n1", "people"), filter_node("n2", "n1", "state", ">", 1))
        fixed = plan(scan("n1", "people"), filter_node("n2", "n1", "state", "=", 2))
        sent = []

        def create(**kwargs):
            sent.append(kwargs["messages"][-1]["content"])
            content = json.dumps(fixed)
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=content))])

        client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))

        result = validate_or_repair_query_plan(broken, client=client, catalog=toy_catalog())

        self.assertTrue(result["was_repaired"])
        self.assertEqual(len(sent), 1)
        self.assertIn("[ambiguity] type_mismatch at n2 (filter)", sent[0])
        self.assertIsNotNone(result["plan_schema"])

    def test_without_catalog_only_the_schema_is_checked(self):
        client = SimpleNamespace()  # would fail if the LLM were called
        broken = plan(scan("n1", "people"), filter_node("n2", "n1", "state", ">", 1))
        result = validate_or_repair_query_plan(broken, client=client)
        self.assertIsNone(result["plan_schema"])


if __name__ == "__main__":
    unittest.main()
