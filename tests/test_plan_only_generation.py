"""Step 1 of the fork: the LLM produces only the query plan, and the plan is
stored as the source of truth for the benchmark item.

Run from the repo root:
    python3 -m unittest discover -s tests
"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.model.QA_LATTE.QueryGeneration.SQL_TYPE_ALONE import (  # noqa: E402
    TableCatalog,
    compile_query_plan,
    extract_query_plan,
    load_query_plan,
    save_query_plan,
)
from src.pipeline.SQL_TYPE_ALONE.versions.v3.prompt import (  # noqa: E402
    BIAS_BLOCKS,
    build_query_plan_prompt,
    QUERY_PLAN_TEMPLATE,
)


PLAN = {
    "nodes": [
        {"id": "n1", "operation": "scan", "table": "people"},
        {"id": "n2", "operation": "scan", "table": "households"},
        # join_type omitted on purpose: the stored plan must fill the default.
        {
            "id": "n3",
            "operation": "join",
            "left_input": "n1",
            "right_input": "n2",
            "left_on": "household_id",
            "right_on": "household_id",
        },
        {
            "id": "n4",
            "operation": "filter",
            "input": "n3",
            "conditions": [{"column": "age", "operator": ">=", "value": 18}],
        },
    ],
    "output": "n4",
}


def tables() -> dict[str, pd.DataFrame]:
    return {
        "people": pd.DataFrame({"household_id": [1, 2], "age": [40, 10]}),
        "households": pd.DataFrame({"household_id": [1, 2], "state": [5, 9]}),
    }


class PromptAsksForPlanOnlyTest(unittest.TestCase):
    def test_template_has_no_question(self):
        self.assertEqual(set(QUERY_PLAN_TEMPLATE), {"query_plan"})

    def test_prompt_never_asks_for_a_question_field(self):
        for bias in [None, *BIAS_BLOCKS]:
            for seed in range(5):
                with self.subTest(bias=bias, seed=seed):
                    prompt = build_query_plan_prompt(
                        dataframes=tables(),
                        dataframe_description="toy tables",
                        bias=bias,
                        random_seed=seed,
                    )
                    self.assertNotIn('"question": "..."', prompt)
                    self.assertIn("Do not write the natural-language question", prompt)
                    self.assertIn('"query_plan"', prompt)


class ExtractQueryPlanTest(unittest.TestCase):
    def test_returns_plan(self):
        self.assertEqual(extract_query_plan({"query_plan": PLAN}), PLAN)

    def test_rejects_question_field(self):
        with self.assertRaises(ValueError):
            extract_query_plan({"question": "Which...?", "query_plan": PLAN})

    def test_rejects_missing_plan(self):
        with self.assertRaises(KeyError):
            extract_query_plan({"nodes": []})


class StoredPlanTest(unittest.TestCase):
    def test_saved_plan_round_trips_to_identical_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = save_query_plan(PLAN, Path(tmp) / "query_000001.json")

            stored = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(stored["nodes"][2]["join_type"], "inner")

            reloaded = load_query_plan(path)
            catalog = TableCatalog(tables())
            self.assertEqual(
                compile_query_plan(reloaded.model_dump(), catalog),
                compile_query_plan(PLAN, catalog),
            )

    def test_refuses_to_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "query_000001.json"
            save_query_plan(PLAN, path)
            with self.assertRaises(FileExistsError):
                save_query_plan(PLAN, path)


class GenerationPipelineWiringTest(unittest.TestCase):
    def test_csv_columns(self):
        from src.pipeline.code_checking_utils import CSV_COLUMNS
        from src.pipeline.SQL_TYPE_ALONE.versions.v2 import generation as gen

        self.assertIs(gen.CSV_COLUMNS, CSV_COLUMNS)
        self.assertNotIn("question_from_llm", CSV_COLUMNS)
        self.assertIn("query_plan_path", CSV_COLUMNS)

    def test_plan_stored_next_to_script(self):
        from src.pipeline.SQL_TYPE_ALONE.versions.v2 import generation as gen

        plan_path = gen.plan_path_from_index(7, version=2)
        script_path = gen.script_path_from_index(7, version=2)
        self.assertEqual(plan_path.parent, script_path.parent)
        self.assertEqual(plan_path.name, "query_000007.json")


if __name__ == "__main__":
    unittest.main()
