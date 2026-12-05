"""Step 4 of the fork: plans (never Python) are repaired, after execution
checks; the number of plans tried is logged; stored code must match its plan.

Run from the repo root:
    python3 -m unittest discover -s tests
"""

import json
import sys
import tempfile
import unittest
import warnings
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from src.model.QA_LATTE.QueryGeneration.SQL_TYPE_ALONE import (  # noqa: E402
    PlanQualityWarning,
    PlanRepairError,
    PlanSemanticError,
    TableCatalog,
    compile_query_plan,
    execute_plan,
    infer_plan_schema,
    validate_or_repair_query_plan,
)
from src.model.QA_LATTE.QueryGeneration.SQL_TYPE_ALONE.plan_execution import clean_cuts  # noqa: E402
from src.model.QA_LATTE.QueryGeneration.SQL_TYPE_ALONE.repair_query_json import build_repair_prompt  # noqa: E402
from test_plan_semantics import filter_node, groupby, plan, scan, toy_catalog  # noqa: E402


def sort(node_id, input_id, by, ascending=False):
    return {"id": node_id, "operation": "sort", "input": input_id, "by": by, "ascending": ascending}


def limit(node_id, input_id, n):
    return {"id": node_id, "operation": "limit", "input": input_id, "n": n}


def fake_client(*plans):
    """An OpenAI-like client returning the given plans, one per call."""
    replies = iter(plans)
    sent = []

    def create(**kwargs):
        sent.append(kwargs["messages"][-1]["content"])
        content = json.dumps(next(replies))
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=content))])

    client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
    return client, sent


def tie_catalog() -> TableCatalog:
    return TableCatalog({"people": pd.DataFrame({"person_id": ["a", "b", "c"], "age": [40.0, 40.0, 30.0]})})


class CompilerDefaultsTest(unittest.TestCase):
    def test_pandas_defaults_are_written_out(self):
        query_plan = plan(
            scan("n1", "people"),
            scan("n2", "households"),
            {"id": "n3", "operation": "join", "left_input": "n1", "right_input": "n2",
             "left_on": "household_id", "right_on": "household_id", "join_type": "inner"},
            groupby("n4", "n3", ["income"], "age", "mean", "avg_age"),
            sort("n5", "n4", "avg_age"),
        )
        code = compile_query_plan(query_plan, toy_catalog())
        self.assertIn("how='inner', sort=False)", code)
        self.assertIn("as_index=False, dropna=True, sort=True)", code)
        self.assertIn("ascending=False, kind='stable')", code)


class LimitOrderTest(unittest.TestCase):
    def test_limit_after_groupby_needs_a_sort(self):
        with self.assertRaises(PlanSemanticError) as ctx:
            infer_plan_schema(
                plan(scan("n1", "people"), groupby("n2", "n1", ["state"], "age", "mean", "avg_age"), limit("n3", "n2", 1)),
                toy_catalog(),
            )
        self.assertEqual([i.code for i in ctx.exception.issues], ["limit_without_order"])

    def test_limit_after_sort_or_on_table_order_is_fine(self):
        infer_plan_schema(
            plan(scan("n1", "people"), groupby("n2", "n1", ["state"], "age", "mean", "avg_age"),
                 sort("n3", "n2", "avg_age"), limit("n4", "n3", 1)),
            toy_catalog(),
        )
        infer_plan_schema(plan(scan("n1", "people"), limit("n2", "n1", 2)), toy_catalog())


class RepairPromptTest(unittest.TestCase):
    def test_asks_for_the_complete_plan_and_lists_the_operations(self):
        prompt = build_repair_prompt({"nodes": [scan("n1", "people")], "output": "n1"}, "some error")
        self.assertIn("lists EVERY node of the plan", prompt)
        self.assertIn("Never return only the changed nodes", prompt)
        self.assertIn("scan, filter, select, join, groupby, sort, limit, semi_join, anti_join, scalar_filter", prompt)


class ExecutionCheckTest(unittest.TestCase):
    def test_tie_at_limit_is_rejected(self):
        query_plan = plan(scan("n1", "people"), sort("n2", "n1", "age"), limit("n3", "n2", 1))
        with self.assertRaises(PlanSemanticError) as ctx:
            execute_plan(query_plan, tie_catalog())
        self.assertEqual([(i.category, i.code) for i in ctx.exception.issues], [("ambiguity", "tie_at_limit")])

    def test_tie_message_lists_the_n_that_work(self):
        query_plan = plan(scan("n1", "people"), sort("n2", "n1", "age"), limit("n3", "n2", 1))
        with self.assertRaises(PlanSemanticError) as ctx:
            execute_plan(query_plan, tie_catalog())
        self.assertIn("n = 2 would cut between different values", ctx.exception.issues[0].message)

    def test_clean_cuts(self):
        values = pd.Series([9, 8, 8, 8, 5, 5, 3, None, None, 1])
        # cuts after rows 1, 4, 6, 7, 9 fall between different values
        self.assertEqual(clean_cuts(values, 3), [1, 4, 6, 7])
        self.assertEqual(clean_cuts(values, 6, k=2), [4, 7])
        self.assertEqual(clean_cuts(pd.Series([2, 2, 2]), 1), [])

    def test_no_clean_cut_says_so(self):
        catalog = TableCatalog({"people": pd.DataFrame({"person_id": ["a", "b", "c"], "age": [40.0, 40.0, 40.0]})})
        query_plan = plan(scan("n1", "people"), sort("n2", "n1", "age"), limit("n3", "n2", 1))
        with self.assertRaises(PlanSemanticError) as ctx:
            execute_plan(query_plan, catalog)
        self.assertIn("No value of n avoids a tie", ctx.exception.issues[0].message)

    def test_tie_is_found_through_order_preserving_steps(self):
        query_plan = plan(
            scan("n1", "people"), sort("n2", "n1", "age"),
            filter_node("n3", "n2", "age", ">", 0), limit("n4", "n3", 1),
        )
        with self.assertRaises(PlanSemanticError):
            execute_plan(query_plan, tie_catalog())

    def test_no_tie_when_the_cut_off_separates_values(self):
        result = execute_plan(
            plan(scan("n1", "people"), sort("n2", "n1", "age"), limit("n3", "n2", 2)), tie_catalog()
        )
        self.assertEqual(sorted(result.answer["person_id"]), ["a", "b"])
        self.assertEqual(result.code, compile_query_plan(
            plan(scan("n1", "people"), sort("n2", "n1", "age"), limit("n3", "n2", 2)), tie_catalog()
        ))

    def test_empty_answer_is_a_quality_issue(self):
        query_plan = plan(scan("n1", "people"), filter_node("n2", "n1", "age", ">", 100))
        with self.assertRaises(PlanSemanticError) as ctx:
            execute_plan(query_plan, toy_catalog())
        self.assertEqual([(i.category, i.code) for i in ctx.exception.issues], [("quality", "empty_answer")])

        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            result = execute_plan(query_plan, toy_catalog(), quality_checks="warn")
        self.assertEqual(len(result.answer), 0)
        self.assertTrue(any(issubclass(w.category, PlanQualityWarning) for w in caught))

    def test_runtime_error_becomes_a_plan_issue(self):
        # A text column made of non-strings passes static checks but makes
        # pandas' .str accessor raise at runtime.
        catalog = TableCatalog({"t": pd.DataFrame({"code": pd.Series([5, 6], dtype=object)})})
        with self.assertRaises(PlanSemanticError) as ctx:
            execute_plan(plan(scan("n1", "t"), filter_node("n2", "n1", "code", "contains", "5")), catalog)
        self.assertEqual([(i.category, i.code) for i in ctx.exception.issues], [("runtime", "runtime_error")])
        self.assertIn("Runtime errors", str(ctx.exception))


class RepairLoopTest(unittest.TestCase):
    tied = plan(scan("n1", "people"), sort("n2", "n1", "age"), limit("n3", "n2", 1))
    fixed = plan(scan("n1", "people"), sort("n2", "n1", "age"), limit("n3", "n2", 2))

    def test_execution_failures_are_repaired_as_plans_and_counted(self):
        client, sent = fake_client(self.fixed)
        result = validate_or_repair_query_plan(self.tied, client=client, catalog=tie_catalog(), execute=True)

        self.assertEqual(result["n_plans"], 2)
        self.assertEqual(
            [(a["attempt"], a["ok"], a["issues"]) for a in result["attempts"]],
            [(1, False, ["ambiguity:tie_at_limit"]), (2, True, [])],
        )
        self.assertIn("tie_at_limit", sent[0])
        self.assertEqual(len(result["execution"].answer), 2)

    def test_gives_up_after_max_attempts_with_the_history(self):
        client, _ = fake_client(self.tied, self.tied)
        with self.assertRaises(PlanRepairError) as ctx:
            validate_or_repair_query_plan(
                self.tied, client=client, catalog=tie_catalog(), execute=True, max_repair_attempts=2
            )
        self.assertEqual(len(ctx.exception.attempts), 3)
        self.assertTrue(all(not a["ok"] for a in ctx.exception.attempts))


class GenerationPipelineTest(unittest.TestCase):
    """generate_one_query on real tables with a fake LLM, then the check stage."""

    bad = {"nodes": [
        {"id": "n1", "operation": "scan", "table": "ii_vlh"},
        {"id": "n2", "operation": "groupby", "input": "n1", "by": [],
         "aggregations": [{"column": "vlh04", "function": "mean", "alias": "avg_safety"}]},
    ], "output": "n2"}
    good = {"nodes": [
        {"id": "n1", "operation": "scan", "table": "ii_vlh"},
        {"id": "n2", "operation": "groupby", "input": "n1", "by": ["vlh04"],
         "aggregations": [{"column": "folio", "function": "count", "alias": "n_households"}]},
    ], "output": "n2"}

    def test_end_to_end(self):
        from src.pipeline import code_checking_utils as utils
        from src.pipeline.SQL_TYPE_ALONE.versions.v2 import generation as gen

        client, _ = fake_client({"query_plan": self.bad}, self.good)

        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            scripts, logs = tmp / "scripts", tmp / "logs"
            scripts.mkdir()
            with mock.patch.object(gen, "PROCESSED_ROOT", tmp), \
                 mock.patch.object(utils, "PROCESSED_ROOT", tmp), \
                 mock.patch.object(gen, "get_generated_script_dir", lambda version: scripts), \
                 mock.patch.object(gen, "get_log_dir", lambda version: logs):
                pd.DataFrame(columns=gen.CSV_COLUMNS).to_csv(gen.get_csv_path(2), index=False)

                gen.generate_one_query(["ii_vlh"], client, query_index=1, version=2, bias="having")

                row = pd.read_csv(gen.get_csv_path(2)).iloc[0]
                self.assertEqual(row["plan_attempts"], 2)

                log = pd.read_csv(logs / "plan_attempts.csv")
                self.assertEqual(log.loc[0, "status"], "accepted")
                self.assertEqual(log.loc[0, "n_plans"], 2)
                self.assertIn("ambiguity:type_mismatch", log.loc[0, "issues_per_attempt"])

                self.assertEqual(utils.check_generated_code_for_row(row), ("yes", ""))

                script = scripts / "query_000001.py"
                script.write_text(script.read_text() + "\n# edited by hand\n")
                status, message = utils.check_generated_code_for_row(row)
                self.assertEqual(status, "plan_code_mismatch")
                self.assertIn("compiles to", message)

    def test_rejected_generation_is_logged(self):
        from src.pipeline.SQL_TYPE_ALONE.versions.v2 import generation as gen

        client, _ = fake_client({"query_plan": self.bad}, self.bad)

        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            scripts, logs = tmp / "scripts", tmp / "logs"
            scripts.mkdir()
            with mock.patch.object(gen, "PROCESSED_ROOT", tmp), \
                 mock.patch.object(gen, "get_generated_script_dir", lambda version: scripts), \
                 mock.patch.object(gen, "get_log_dir", lambda version: logs):
                pd.DataFrame(columns=gen.CSV_COLUMNS).to_csv(gen.get_csv_path(2), index=False)

                with self.assertRaises(PlanRepairError):
                    gen.generate_one_query(["ii_vlh"], client, query_index=1, version=2, max_repair_attempts=1)

                log = pd.read_csv(logs / "plan_attempts.csv")
                self.assertEqual((log.loc[0, "status"], log.loc[0, "n_plans"]), ("rejected", 2))
                self.assertEqual(list(scripts.iterdir()), [], "nothing is saved for a rejected query")
                self.assertEqual(len(pd.read_csv(gen.get_csv_path(2))), 0)


class PromptVisibilityTest(unittest.TestCase):
    def test_columns_without_a_unique_name_are_hidden_from_the_llm(self):
        from src.pipeline.SQL_TYPE_ALONE.versions.v2 import generation as gen

        tables = gen.load_tables(["ii_in"])
        catalog = TableCatalog(tables, gen.load_codebooks(["ii_in"]))
        visible = gen.nameable_columns(catalog)["ii_in"]

        self.assertNotIn("in01a10_1", visible)   # shares its meaning with in01a10_2
        self.assertIn("folio", visible)
        description = gen.build_description(["ii_in"], keep_columns={"ii_in": visible})
        self.assertNotIn('Column "in01a10_1"', description)
        self.assertIn('Column "folio"', description)


if __name__ == "__main__":
    unittest.main()
