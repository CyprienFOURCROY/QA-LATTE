"""Step 6: the whole pipeline from an empty processed/ folder, on real tables
with a fake LLM: generate -> check -> gold answers -> viewer API.

Run from the repo root:
    python3 -m unittest discover -s tests
"""

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def fake_openai(replies):
    """Stands in for LLMClient (an openai.OpenAI drop-in): returns the given JSON replies in order."""
    replies = iter(replies)

    def create(**kwargs):
        content = json.dumps(next(replies))
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=content))])

    client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
    return lambda api_key=None: client


def load_viewer():
    spec = importlib.util.spec_from_file_location("viewer_app", ROOT / "viewer" / "app.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


BAD = {"nodes": [  # mean of state codes: rejected (type_mismatch)
    {"id": "n1", "operation": "scan", "table": "ii_portad"},
    {"id": "n2", "operation": "groupby", "input": "n1", "by": [],
     "aggregations": [{"column": "ent", "function": "mean", "alias": "avg_state"}]},
], "output": "n2"}

GOOD = {"nodes": [
    {"id": "n1", "operation": "scan", "table": "ii_portad"},
    {"id": "n2", "operation": "groupby", "input": "n1", "by": ["ent"],
     "aggregations": [{"column": "folio", "function": "count", "alias": "n_households"}]},
    {"id": "n3", "operation": "sort", "input": "n2", "by": "n_households", "ascending": False},
], "output": "n3"}

GOOD_2 = {"nodes": [
    {"id": "n1", "operation": "scan", "table": "ii_portad"},
    {"id": "n2", "operation": "filter", "input": "n1",
     "conditions": [{"column": "edad", "operator": ">=", "value": 60}]},
    {"id": "n3", "operation": "groupby", "input": "n2", "by": ["ent"],
     "aggregations": [{"column": "edad", "function": "mean", "alias": "avg_age_60_plus"}]},
], "output": "n3"}


class FullPipelineTest(unittest.TestCase):
    def test_generate_check_gold_and_view(self):
        from src.pipeline import code_checking_utils as utils
        from src.pipeline.SQL_TYPE_ALONE import SQL_TYPE_Check_Code as check
        from src.pipeline.SQL_TYPE_ALONE.versions.v2 import generation as gen
        from src.pipeline.SQL_TYPE_ALONE import SQL_TYPE_creating_gold_answer as gold

        viewer = load_viewer()

        with tempfile.TemporaryDirectory() as tmp:
            processed = Path(tmp) / "processed"  # does not exist yet
            patches = [
                mock.patch.object(gen, "PROCESSED_ROOT", processed),
                mock.patch.object(gen, "LOGS_ROOT", processed / "logs" / "SQL_TYPE_ALONE"),
                mock.patch.object(gen, "LLMClient", fake_openai([{"query_plan": BAD}, GOOD, {"query_plan": GOOD_2}])),
                mock.patch.object(utils, "PROCESSED_ROOT", processed),
                mock.patch.object(gold, "PROCESSED_ROOT", processed),
                mock.patch.object(viewer, "PROCESSED_ROOT", processed),
                mock.patch.object(viewer, "EVAL_ROOT", Path(tmp) / "evaluation"),
                mock.patch.dict("os.environ", {"API_KEY": "test"}),
            ]
            for p in patches:
                p.start()
            self.addCleanup(lambda: [p.stop() for p in patches])

            gen.main(n_queries=2, version=2)
            check.main(version=2)
            gold.main(version=2)

            df = pd.read_csv(processed / "dataset_query_v2.csv")
            self.assertEqual(list(df["plan_attempts"]), [2, 1])
            self.assertEqual(list(df["check_if_code_works"]), ["yes", "yes"])
            self.assertTrue(df["question"].str.contains('"State"').all())
            self.assertNotIn("natural_question_arisen_from_code", df.columns)

            gold_files = sorted(p.name for p in (processed / "gold_answer" / "SQL_TYPE_ALONE" / "v2" / "hh09dta_b2").iterdir())
            self.assertEqual(gold_files, ["df_query_000001.csv", "df_query_000002.csv"])

            client = viewer.app.test_client()
            config = client.get("/api/config").get_json()
            self.assertEqual(config["question_types"], [{"name": "SQL_TYPE_ALONE", "versioned": True, "versions": [2]}])

            args = "question_type=SQL_TYPE_ALONE&dataset=hh09dta_b2&version=2"
            queries = client.get(f"/api/queries?{args}").get_json()
            self.assertEqual([q["query_name"] for q in queries], ["query_000001", "query_000002"])
            self.assertEqual(queries[0]["question"], df["question"][0])

            detail = client.get(f"/api/query_detail?{args}&query_name=query_000001").get_json()["benchmark"]
            self.assertEqual(json.loads(detail["query_plan"])["output"], "n3")
            self.assertEqual(detail["plan_attempts"], 2)
            self.assertEqual(detail["attempt_history"], [["ambiguity:type_mismatch"], []])
            self.assertEqual(detail["gold_answer"]["columns"], ["ent", "n_households"])
            self.assertNotIn("question_from_llm", detail)


if __name__ == "__main__":
    unittest.main()
