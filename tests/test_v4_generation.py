"""v4 generation (src/pipeline/SQL_TYPE_ALONE/versions/v4/): count bias
(COUNT(column) vs COUNT(*)) instead of nested aggregation, and one imposed
column per table shown to the LLM, checked by the Pydantic schema. No API call."""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import pandas as pd
from pydantic import ValidationError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.model.QA_LATTE.QueryGeneration.SQL_TYPE_ALONE import (  # noqa: E402
    PlanSemanticError,
    TableCatalog,
    execute_plan,
    validate_query_plan,
)
from src.model.QA_LATTE.QueryGeneration.SQL_TYPE_ALONE.repair_query_json import _issue_codes  # noqa: E402
from src.pipeline import code_checking_utils as utils  # noqa: E402
from src.pipeline.SQL_TYPE_ALONE import SQL_TYPE_Generation as dispatcher  # noqa: E402
from src.pipeline.SQL_TYPE_ALONE.versions.v3 import generation as v3  # noqa: E402
from src.pipeline.SQL_TYPE_ALONE.versions.v3 import prompt as v3_prompt  # noqa: E402
from src.pipeline.SQL_TYPE_ALONE.versions.v4 import generation as v4  # noqa: E402
from src.pipeline.SQL_TYPE_ALONE.versions.v4 import prompt as v4_prompt  # noqa: E402
from src.pipeline.SQL_TYPE_ALONE.versions.v4.checks import count_differs_from_rows  # noqa: E402


def plan_with(*nodes, output):
    return {"nodes": list(nodes), "output": output}


SCAN_AH = {"id": "n1", "operation": "scan", "table": "ii_ah"}


class VersionLayoutTest(unittest.TestCase):
    def test_dispatcher_finds_each_version(self):
        self.assertEqual(dispatcher.available_versions(), [2, 3, 4])
        self.assertEqual(dispatcher.version_module(4).VERSION, 4)
        self.assertEqual(dispatcher.version_module(3).GENERATION_MODEL, "Qwen/Qwen3.6-27B")
        self.assertEqual(dispatcher.version_module(2).GENERATION_MODEL, "gpt-5")
        with self.assertRaises(SystemExit):
            dispatcher.version_module(1)

    def test_v4_replaces_nested_aggregation_by_count_column(self):
        self.assertIn("count_column", v4.BIAS_ROTATION)
        self.assertNotIn("nested_aggregation", v4.BIAS_ROTATION)
        self.assertEqual(set(v4_prompt.BIAS_BLOCKS), set(v4.BIAS_ROTATION))
        # v3 is untouched
        self.assertIn("nested_aggregation", v3.BIAS_ROTATION)
        self.assertIn("nested_aggregation", v3_prompt.BIAS_BLOCKS)

    def test_count_block_text(self):
        import random
        text = v4_prompt.BIAS_BLOCKS["count_column"](random.Random(1))
        self.assertIn("COUNT(column)", text)
        self.assertIn('"function": "count"', text)


N_ROWS = v4.MIN_RECORDED_VALUES


class RequiredColumnsDrawTest(unittest.TestCase):
    VISIBLE = {"ii_portad": ["folio", "ls", "ent", "edad", "rel"], "ii_ah": ["folio", "ls", "ah03a", "ah03b", "ah03c", "ah04a_2", "rare"]}
    N = N_ROWS
    TABLES = {
        "ii_portad": pd.DataFrame({c: range(N_ROWS) for c in ["folio", "ls", "ent", "edad", "rel"]}),
        "ii_ah": pd.DataFrame({"folio": range(N), "ls": range(N), "ah03a": range(N), "ah03b": range(N), "ah03c": range(N), "ah04a_2": range(N),
                               "rare": [1.0] + [None] * (N - 1)}),
    }

    def draw(self, seed):
        return v4.draw_required_columns(seed, self.VISIBLE, self.TABLES)

    def test_one_column_per_table_never_a_key_nor_a_sparse_column(self):
        for seed in range(50):
            req = self.draw(seed)
            self.assertEqual([r.split(".")[0] for r in req], ["ii_ah"])  # none for ii_portad
            for r in req:
                table, column = r.split(".")
                self.assertIn(column, self.VISIBLE[table])
                self.assertNotIn(column, {"folio", "ls", "rare"})

    def test_same_seed_same_columns_and_seeds_vary(self):
        self.assertEqual(self.draw(7), self.draw(7))
        self.assertEqual(len({tuple(self.draw(s)) for s in range(50)}), 4)  # every eligible column of ii_ah

    def test_columns_without_codebook_meaning_are_hidden(self):
        names = ["ii_ah"]
        catalog = TableCatalog(tables=v4.load_tables(names), codebooks=v4.load_codebooks(names))
        shown = v4.nameable_columns(catalog)["ii_ah"]
        self.assertNotIn("ah05n", shown)
        self.assertIn("ah03a", shown)
        self.assertIn("folio", shown)

    def test_prompt_lists_every_required_column(self):
        tables, nested = v4.draw_query_setup(42, 2, 3)
        _, prompt, required = v4.build_generation_prompt(tables, nested, "having", 42)
        self.assertEqual(len(required), len(tables) - 1)  # every table but ii_portad
        self.assertFalse(any(r.startswith("ii_portad.") for r in required))
        self.assertIn("REQUIRED COLUMNS", prompt)
        self.assertIn("every column listed under REQUIRED COLUMNS is used at least once", prompt)
        for r in required:
            self.assertIn(f"- {r}: ", prompt)


class RequiredColumnsSchemaTest(unittest.TestCase):
    PLAN = plan_with(
        SCAN_AH,
        {"id": "n2", "operation": "filter", "input": "n1", "conditions": [{"column": "ah03a", "operator": "=", "value": 1}]},
        {"id": "n3", "operation": "select", "input": "n2", "columns": ["folio", "ii_ah.ah04a_2"]},
        output="n3",
    )

    def test_no_requirement_no_check(self):
        validate_query_plan(self.PLAN)

    def test_any_reference_counts(self):
        # bare name in a filter, qualified name in a select only
        validate_query_plan(self.PLAN, required_columns=["ii_ah.ah03a", "ii_ah.ah04a_2"])

    def test_missing_column_is_a_schema_error_with_its_own_code(self):
        with self.assertRaises(ValidationError) as ctx:
            validate_query_plan(self.PLAN, required_columns=["ii_ah.ah03a", "ii_vlh.vlh04"])
        self.assertIn("ii_vlh.vlh04", str(ctx.exception))
        self.assertEqual(_issue_codes(ctx.exception), ["schema:required_column_unused"])


class CountCheckTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = TableCatalog(tables={"ii_ah": pd.read_stata(ROOT / "raw_data/hh09dta_b2/ii_ah.dta")})

    def run_plan(self, aggregations):
        plan = plan_with(
            SCAN_AH,
            {"id": "n2", "operation": "groupby", "input": "n1", "by": ["ah03a"], "aggregations": aggregations},
            output="n2",
        )
        return execute_plan(plan, self.catalog, quality_checks="error", extra_checks=(count_differs_from_rows,))

    def test_count_of_a_column_with_missing_values_passes(self):
        # "Value living house" is missing for households that do not own one.
        self.run_plan([{"column": "ah04a_2", "function": "count", "alias": "n_valued"},
                       {"column": "folio", "function": "count", "alias": "n_households"}])

    def test_count_equal_to_rows_is_rejected(self):
        with self.assertRaises(PlanSemanticError) as ctx:
            self.run_plan([{"column": "folio", "function": "count", "alias": "n_households"}])
        issue = ctx.exception.issues[0]
        self.assertEqual(issue.code, "count_equals_rows")
        self.assertIn("missing values", issue.message)

    def test_no_count_is_rejected(self):
        with self.assertRaises(PlanSemanticError) as ctx:
            self.run_plan([{"column": "ah04a_2", "function": "mean", "alias": "avg_value"}])
        self.assertIn("no count aggregation", ctx.exception.issues[0].message)


class CsvExtraColumnTest(unittest.TestCase):
    def test_save_keeps_version_columns(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(utils, "PROCESSED_ROOT", Path(tmp)):
            df = pd.DataFrame([{c: "" for c in v4.CSV_COLUMNS_V4}])
            df["required_columns"] = '["ii_ah.ah03a"]'
            utils.save_dataset_csv(df, version=4)
            saved = pd.read_csv(Path(tmp) / "dataset_query_v4.csv")
            self.assertEqual(list(saved.columns), v4.CSV_COLUMNS_V4)
            self.assertEqual(saved.required_columns.iloc[0], '["ii_ah.ah03a"]')


if __name__ == "__main__":
    unittest.main()


# ---------------------------------------------------------------------------
# Repair of 2026-12-14: count wording, four biases, column statistics
# ---------------------------------------------------------------------------

FIXTURES = Path(__file__).resolve().parent / "fixtures"


def v4_catalog(names):
    from src.model.QA_LATTE.QueryGeneration.SQL_TYPE_ALONE import load_table_metadata
    return TableCatalog(tables=v4.load_tables(names), codebooks=v4.load_codebooks(names),
                        metadata=load_table_metadata(v4.DATA_DIR / "table_metadata.json"))


class AnswerCountWordingTest(unittest.TestCase):
    """A count of a column with coded answers asks for the households that
    answered ("with an answer recorded to"), whatever the answer; models read
    "with a recorded "X?"" as "X is Yes". Amounts keep "with a recorded"."""

    @classmethod
    def setUpClass(cls):
        import json
        from src.model.QA_LATTE.QueryGeneration.SQL_TYPE_ALONE import verbalize_plan
        cls.verbalize = staticmethod(verbalize_plan)
        cls.plans = {q: json.loads((FIXTURES / f"query_v4_{q}_plan.json").read_text()) for q in ("000064", "000054")}
        scanned = {n["table"] for plan in cls.plans.values() for n in plan["nodes"] if n["operation"] == "scan"}
        cls.catalog = v4_catalog(sorted(scanned))

    def question(self, q, **options):
        return self.verbalize(self.plans[q], self.catalog, **options)

    def test_coded_column_count_v4_wording(self):
        # query_000064 counts ah03n ("HHM owns other assets?", Yes/No)
        self.assertIn('with an answer recorded to "HHM owns other assets?"',
                      self.question("000064", **v4.QUESTION_OPTIONS))
        self.assertIn('with a recorded "HHM owns other assets?"', self.question("000064"))

    def test_amount_column_count_unchanged(self):
        # query_000054 counts crh04_2 ("Value pesos total debts + interests", an amount)
        for options in ({}, v4.QUESTION_OPTIONS):
            question = self.question("000054", **options)
            self.assertIn('with a recorded "Value pesos total debts + interests"', question)
            self.assertNotIn("answer recorded", question)

    def test_which_columns_have_coded_answers(self):
        from src.model.QA_LATTE.QueryGeneration.SQL_TYPE_ALONE.question_from_plan import _Lexicon
        catalog = v4_catalog(["ii_ah", "ii_vlh", "ii_crh"])
        lex = _Lexicon(catalog)
        info = {(c.table, c.name): c for t in catalog.tables for c in catalog.columns(t)}
        expected = {
            ("ii_ah", "ah03n"): True,       # labels Yes/No
            ("ii_crh", "crh04_1"): True,    # labels Value/DK, name without "?"
            ("ii_ah", "ah04d1_1"): True,    # "Value motor car?", codes 1/8, no labels
            ("ii_vlh", "vlh03"): False,     # "Age in which he arrived in house?": ages
            ("ii_crh", "crh04_2"): False,   # amount
        }
        for key, coded in expected.items():
            self.assertEqual(lex.has_coded_answers(info[key]), coded, key)

    def test_regenerate_uses_the_version_options(self):
        from src.pipeline.SQL_TYPE_ALONE.SQL_TYPE_Regenerate_Questions import question_options
        self.assertEqual(question_options(4), {"answer_counts": True})
        self.assertEqual(question_options(3), {})
        self.assertEqual(question_options(1), {})


class FourBiasesTest(unittest.TestCase):
    def test_join_fanout_dropped(self):
        self.assertEqual(v4.BIAS_ROTATION, ["having", "scalar_filter", "multi_join", "count_column"])
        self.assertEqual(set(v4_prompt.BIAS_BLOCKS), set(v4.BIAS_ROTATION))
        self.assertEqual([v4.get_bias_for_query_index(4, i) for i in range(1, 6)],
                         ["having", "scalar_filter", "multi_join", "count_column", "having"])
        # v3 keeps its five biases
        self.assertIn("join_fanout", v3.BIAS_ROTATION)


class ColumnStatisticsTest(unittest.TestCase):
    frame = pd.DataFrame({
        "folio": ["a", "b", "c", "d"],
        "amount": [1.0, 3.0, None, 8.0],
        "owns": [1.0, 3.0, 3.0, None],
        "empty": [None, None, None, None],
    })

    def test_lines(self):
        text = v4_prompt.column_statistics({"t": self.frame}, {"t": {"owns"}})
        self.assertEqual(text.splitlines(), [
            "t (4 rows)",
            "- folio: 4 recorded, 0 missing; 4 distinct values",
            "- amount: 3 recorded, 1 missing; min 1, max 8, mean 4, median 3",
            "- owns: 3 recorded, 1 missing; codes: 3 (2), 1 (1)",
            "- empty: 0 recorded, 4 missing",
        ])

    def test_many_codes_are_cut(self):
        frame = pd.DataFrame({"code": [float(i) for i in range(20)]})
        line = v4_prompt.column_statistics({"t": frame}, {"t": {"code"}}).splitlines()[1]
        self.assertTrue(line.endswith(", ... (8 more codes)"), line)

    def test_in_the_generation_prompt(self):
        catalog, prompt, _ = v4.build_generation_prompt(["ii_portad", "ii_ah"], 2, "having", 7)
        self.assertIn("COLUMN STATISTICS", prompt)
        self.assertIn("- edad: 9,092 recorded, 0 missing; min 14, max 101", prompt)
        self.assertRegex(prompt, r"- ah03a: [\d,]+ recorded, [\d,]+ missing; codes: 1 \(")
