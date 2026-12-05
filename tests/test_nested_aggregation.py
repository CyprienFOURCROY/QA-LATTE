"""Nested aggregation: a groupby whose input is another groupby node and whose
aggregation column is an alias produced by that inner groupby.

Run from the repo root:
    python3 -m unittest discover -s tests
"""

import sys
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.model.QA_LATTE.QueryGeneration.SQL_TYPE_ALONE import (  # noqa: E402
    TableCatalog,
    compile_query_plan,
    execute_query_plan,
    validate_query_plan,
)
from src.pipeline.SQL_TYPE_ALONE.versions.v3.prompt import (  # noqa: E402
    BIAS_BLOCKS,
    build_query_plan_prompt,
)


def people_tables() -> dict[str, pd.DataFrame]:
    return {
        "people": pd.DataFrame(
            {"household_id": [1, 1, 2], "age": [40, 10, 30]}
        )
    }


def nested_plan(outer_by: list[str], inner_by: list[str]) -> dict:
    return {
        "nodes": [
            {"id": "n1", "operation": "scan", "table": "people"},
            {
                "id": "n2",
                "operation": "groupby",
                "input": "n1",
                "by": inner_by,
                "aggregations": [
                    {"column": "age", "function": "max", "alias": "oldest_age"}
                ],
            },
            {
                "id": "n3",
                "operation": "groupby",
                "input": "n2",
                "by": outer_by,
                "aggregations": [
                    {
                        "column": "oldest_age",
                        "function": "mean",
                        "alias": "avg_oldest_age",
                    }
                ],
            },
        ],
        "output": "n3",
    }


class NestedAggregationTest(unittest.TestCase):
    def test_schema_accepts_groupby_over_groupby(self):
        plan = validate_query_plan(nested_plan([], ["household_id"]))
        outer = plan.nodes[2]
        self.assertEqual(outer.input, "n2")
        self.assertEqual(outer.by, [])
        self.assertEqual(outer.aggregations[0].column, "oldest_age")

    def test_max_per_household_then_mean_is_35(self):
        # household 1: max(40, 10) = 40; household 2: max(30) = 30; mean = 35
        plan = nested_plan([], ["household_id"])
        result = execute_query_plan(plan, people_tables())

        self.assertEqual(list(result.columns), ["avg_oldest_age"])
        self.assertEqual(len(result), 1)
        self.assertEqual(result["avg_oldest_age"].iloc[0], 35)

        # Single-level aggregation gives a different answer (the trap).
        self.assertNotEqual(people_tables()["people"]["age"].mean(), 35)

    def test_outer_groupby_with_keys(self):
        tables = {
            "people": pd.DataFrame(
                {
                    "state": ["A", "A", "A", "B"],
                    "household_id": [1, 1, 2, 3],
                    "age": [40, 10, 30, 50],
                }
            )
        }
        plan = nested_plan(["state"], ["household_id", "state"])
        result = execute_query_plan(plan, tables).sort_values("state")

        self.assertEqual(result["state"].tolist(), ["A", "B"])
        self.assertEqual(result["avg_oldest_age"].tolist(), [35, 50])

    def test_compiled_code_references_inner_alias(self):
        code = compile_query_plan(
            nested_plan([], ["household_id"]), TableCatalog(people_tables())
        )
        self.assertIn("n2['oldest_age'].mean()", code)

    def test_prompt_builds_with_nested_aggregation_bias(self):
        self.assertIn("nested_aggregation", BIAS_BLOCKS)
        self.assertNotIn("column_provenance", BIAS_BLOCKS)

        prompt = build_query_plan_prompt(
            dataframes=people_tables(),
            dataframe_description="people: one row per household member",
            bias="nested_aggregation",
            random_seed=0,
        )
        self.assertIn("NESTED AGGREGATION", prompt)

    def test_generation_rotation_only_uses_registered_biases(self):
        from src.pipeline.SQL_TYPE_ALONE.versions.v3.generation import (
            BIAS_ROTATION,
        )

        self.assertIn("nested_aggregation", BIAS_ROTATION)
        for bias in BIAS_ROTATION:
            self.assertIn(bias, BIAS_BLOCKS)


if __name__ == "__main__":
    unittest.main()
