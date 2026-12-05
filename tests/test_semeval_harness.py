"""SemEval-8 ITUNLP runners: shared harness (imports, execution, labels),
model routing, the one-prompt baseline (same first prompt as the agent) and
the agent's repair loop (--max-retries).

Run from the repo root:
    python3 -m unittest discover -s tests
"""

import importlib.util
import os
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def load(name, path):
    os.environ.setdefault("API_KEY", "test")  # the agent modules build a client at import
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


SEMEVAL = load("semeval_runner", ROOT / "evaluation" / "generate_and_execute_semeval.py")
BASELINE = load("baseline_runner", ROOT / "evaluation" / "generate_and_execute_baseline_one_prompt.py")
HARNESS = SEMEVAL.harness
import utilities.agents_modified_for_QA_LATTE as semeval_agent  # noqa: E402  (path set by the runner)
import one_prompt_agent as baseline_agent  # noqa: E402

GOOD_CODE = "import pandas as pd\nimport numpy as np\n\ndef run_query(tables):\n    return pd.DataFrame()"


def fake_provider(sent, reasoning_tokens=0, content=GOOD_CODE):
    def create(**request):
        sent.update(request)
        message = unittest.mock.Mock(content=content)
        usage = unittest.mock.Mock(completion_tokens=10)
        usage.completion_tokens_details.reasoning_tokens = reasoning_tokens
        return unittest.mock.Mock(choices=[unittest.mock.Mock(message=message, finish_reason="stop")], usage=usage)
    fake = unittest.mock.Mock()
    fake.chat.completions.create = create
    return fake


class EnsureImportsTest(unittest.TestCase):
    def test_missing_pandas_import_is_added_and_code_runs(self):
        # The exact failure seen with gpt-4.1 on query_000005.
        code = (
            "def run_query(tables):\n"
            "    import numpy as np\n"
            "    return pd.DataFrame({'a': [np.mean([1, 2])]})\n"
        )
        fixed = HARNESS.ensure_imports(code)
        self.assertTrue(fixed.startswith("import pandas as pd\n"))
        self.assertEqual(HARNESS.execute_generated_code(fixed, {})["a"].tolist(), [1.5])

    def test_both_imports_added_when_absent(self):
        fixed = HARNESS.ensure_imports("def run_query(tables):\n    return None\n")
        self.assertEqual(fixed.splitlines()[:2], ["import pandas as pd", "import numpy as np"])

    def test_code_with_both_imports_is_unchanged(self):
        code = "import pandas as pd\nimport numpy as np\n\ndef run_query(tables):\n    return pd.DataFrame()\n"
        self.assertEqual(HARNESS.ensure_imports(code), code)

    def test_prompt_asks_for_both_imports(self):
        for path in [
            ROOT / "src" / "model" / "semeval8-itunlp" / "utilities" / "agents_modified_for_QA_LATTE.py",
            ROOT / "src" / "model" / "baseline_one_prompt_semeval8_itunlp" / "one_prompt_agent.py",
        ]:
            source = path.read_text()
            self.assertIn("import pandas as pd\nimport numpy as np", source)
            self.assertIn("MUST start with these two import lines", source)


class _HFEnv(unittest.TestCase):
    def setUp(self):
        self.env = unittest.mock.patch.dict(os.environ, {
            "MODEL_TEST_QWEN": "Qwen/Qwen3.5-9B",
            "HF_TOKEN": "hf_test",
            "HF_BASE_URL": "https://router.huggingface.co/v1",
            "MISTRAL_AI_API_KEY": "mistral_test",
        })
        self.env.start()
        semeval_agent._HF_PROVIDER = baseline_agent._HF_PROVIDER = None
        semeval_agent._MISTRAL_PROVIDER = baseline_agent._MISTRAL_PROVIDER = None

    def tearDown(self):
        self.env.stop()
        semeval_agent._HF_PROVIDER = baseline_agent._HF_PROVIDER = None
        semeval_agent._MISTRAL_PROVIDER = baseline_agent._MISTRAL_PROVIDER = None


class LabelsAndRoutingTest(_HFEnv):
    """Open models listed as MODEL_* in .env go to the HF router; gpt-* to OpenAI."""

    def test_model_variable_name_resolves_to_its_id(self):
        for agent in (semeval_agent, baseline_agent):
            self.assertEqual(agent.resolve_model("MODEL_TEST_QWEN"), "Qwen/Qwen3.5-9B")
            self.assertEqual(agent.resolve_model("gpt-5"), "gpt-5")

    def test_labels(self):
        self.assertEqual(SEMEVAL.model_label("gpt-4.1"), "SEMEVAL8_GPT_4.1")
        self.assertEqual(SEMEVAL.model_label("MODEL_TEST_QWEN"), "SEMEVAL8_QWEN3.5_9B")
        self.assertEqual(SEMEVAL.model_label("Qwen/Qwen3.5-9B", False), "SEMEVAL8_QWEN3.5_9B_NOTHINK")
        self.assertEqual(SEMEVAL.model_label("gpt-5", None, 0), "SEMEVAL8_GPT_5_RETRIES0")
        self.assertEqual(BASELINE.model_label("gpt-4.1"), "BASELINE_ONE_PROMPT_GPT_4.1")
        self.assertEqual(BASELINE.model_label("MODEL_TEST_QWEN", True), "BASELINE_ONE_PROMPT_QWEN3.5_9B_THINK")
        self.assertEqual(BASELINE.model_label("gpt-5", False), "BASELINE_ONE_PROMPT_GPT_5")
        self.assertEqual(BASELINE.model_label("google/gemma-4-E2B-it"), "BASELINE_ONE_PROMPT_GEMMA_4_E2B_IT")

    def test_provider_routing(self):
        for agent in (semeval_agent, baseline_agent):
            self.assertIs(agent.provider_for("gpt-5"), agent.OPENAI_PROVIDER)
            hf = agent.provider_for("Qwen/Qwen3.5-9B")
            self.assertEqual(str(hf.base_url).rstrip("/"), "https://router.huggingface.co/v1")
            self.assertEqual(hf.api_key, "hf_test")
            mistral = agent.provider_for("mistral-small-2603")
            self.assertEqual(str(mistral.base_url).rstrip("/"), "https://api.mistral.ai/v1")
            self.assertEqual(mistral.api_key, "mistral_test")

    def test_mistral_request(self):
        """Mistral API: open-model request, thinking off = reasoning_effort none, no provider suffix."""
        sent = {}
        baseline_agent._MISTRAL_PROVIDER = fake_provider(sent)
        baseline_agent.get_pandas_code("d", "q", "s", model="mistral-small-2603", thinking=False, max_tokens=8192, hf_provider="parasail")
        self.assertEqual(sent["model"], "mistral-small-2603")
        self.assertEqual(sent["max_tokens"], 8192)
        self.assertEqual(sent["temperature"], 0)
        self.assertEqual(sent["extra_body"], {"reasoning_effort": "none"})
        self.assertNotIn("max_completion_tokens", sent)
        self.assertEqual(BASELINE.model_label("mistral-small-2603", False), "BASELINE_ONE_PROMPT_MISTRAL_SMALL_2603_NOTHINK")

    def test_hf_request_uses_max_tokens_and_temperature(self):
        sent = {}
        baseline_agent._HF_PROVIDER = fake_provider(sent)
        code = baseline_agent.get_pandas_code("d", "q", "s", model="MODEL_TEST_QWEN")
        self.assertTrue(code.startswith("import pandas as pd"))
        self.assertEqual(sent["model"], "Qwen/Qwen3.5-9B")
        self.assertEqual(sent["max_tokens"], baseline_agent.HF_MAX_TOKENS)
        self.assertEqual(sent["temperature"], 0)
        self.assertNotIn("max_completion_tokens", sent)

    def test_empty_answer_raises(self):
        for agent in (semeval_agent, baseline_agent):
            agent._HF_PROVIDER = fake_provider({}, content="")
            with self.assertRaisesRegex(RuntimeError, "returned no code"):
                agent.get_pandas_code("d", "q", "s", model="Qwen/Qwen3.5-9B")

    def test_thinking_off_request(self):
        sent = {}
        baseline_agent._HF_PROVIDER = fake_provider(sent)
        baseline_agent.get_pandas_code("d", "q", "s", model="MODEL_TEST_QWEN", thinking=False, max_tokens=65536, hf_provider="parasail")
        self.assertEqual(sent["model"], "Qwen/Qwen3.5-9B:parasail")
        self.assertEqual(sent["max_tokens"], 65536)
        self.assertEqual(sent["extra_body"], {"reasoning_effort": "none"})

    def test_thinking_on_request_has_no_switch(self):
        sent = {}
        baseline_agent._HF_PROVIDER = fake_provider(sent)
        baseline_agent.get_pandas_code("d", "q", "s", model="MODEL_TEST_QWEN", thinking=True)
        self.assertNotIn("extra_body", sent)

    def test_thinking_off_ignored_by_provider_raises(self):
        baseline_agent._HF_PROVIDER = fake_provider({}, reasoning_tokens=300)
        with self.assertRaisesRegex(RuntimeError, "ignores reasoning_effort=none"):
            baseline_agent.get_pandas_code("d", "q", "s", model="MODEL_TEST_QWEN", thinking=False)


class BaselineIsTheAgentsFirstPromptTest(_HFEnv):
    """The one-prompt baseline sends exactly the request of the agent's first attempt."""

    def test_same_request(self):
        for model, kwargs in [
            ("Qwen/Qwen3.5-9B", {"thinking": False, "max_tokens": 1000, "hf_provider": "parasail"}),
            ("Qwen/Qwen3.5-9B", {}),
            ("gpt-4.1", {}),
            ("gpt-5", {}),
            ("mistral-small-2603", {"thinking": False, "max_tokens": 8192}),
        ]:
            sent_semeval, sent_baseline = {}, {}
            with unittest.mock.patch.object(semeval_agent, "OPENAI_PROVIDER", fake_provider(sent_semeval)), \
                 unittest.mock.patch.object(baseline_agent, "OPENAI_PROVIDER", fake_provider(sent_baseline)):
                semeval_agent._HF_PROVIDER = semeval_agent._MISTRAL_PROVIDER = fake_provider(sent_semeval)
                baseline_agent._HF_PROVIDER = baseline_agent._MISTRAL_PROVIDER = fake_provider(sent_baseline)
                semeval_agent.get_pandas_code("hh09dta_b2", "How many?", "TABLE: t", model=model, **kwargs)
                baseline_agent.get_pandas_code("hh09dta_b2", "How many?", "TABLE: t", model=model, **kwargs)
            self.assertEqual(sent_semeval, sent_baseline, model)


class RepairLoopTest(unittest.TestCase):
    """generate_and_execute_semeval.solve_with_repairs: the model sees the failed code and its error."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.script = Path(self.tmp.name) / "query_000001.py"

    def tearDown(self):
        self.tmp.cleanup()

    def scripted(self, codes):
        calls = []

        def generate(failed):
            calls.append(failed)
            return codes[len(calls) - 1]
        return generate, calls

    BAD = "def run_query(tables):\n    return tables['ii_x_enriched']\n"
    GOOD = "def run_query(tables):\n    return pd.DataFrame({'n': [3]})\n"

    def test_repaired_on_second_attempt(self):
        generate, calls = self.scripted([self.BAD, self.GOOD])
        log = []
        result = SEMEVAL.solve_with_repairs(generate, {}, 2, self.script, log)
        self.assertEqual(result["n"].tolist(), [3])
        self.assertEqual(len(calls), 2)
        self.assertIsNone(calls[0])
        (failed_code, error), = calls[1]
        self.assertIn("ii_x_enriched", failed_code)
        self.assertEqual(error, "KeyError: 'ii_x_enriched'")
        self.assertIn("ii_x_enriched", (self.script.parent / "query_000001_attempt1.py").read_text())
        self.assertIn("'n': [3]", self.script.read_text())
        self.assertEqual(log[-1], "Attempts: 2")

    def test_gives_up_after_max_retries_with_all_failures_shown(self):
        generate, calls = self.scripted([self.BAD] * 3)
        with self.assertRaises(KeyError):
            SEMEVAL.solve_with_repairs(generate, {}, 2, self.script, [])
        self.assertEqual([None if c is None else len(c) for c in calls], [None, 1, 2])

    def test_zero_retries_is_one_prompt(self):
        generate, calls = self.scripted([self.BAD])
        with self.assertRaises(KeyError):
            SEMEVAL.solve_with_repairs(generate, {}, 0, self.script, [])
        self.assertEqual(calls, [None])

    def test_success_first_time_makes_one_call(self):
        generate, calls = self.scripted([self.GOOD])
        log = []
        SEMEVAL.solve_with_repairs(generate, {}, 2, self.script, log)
        self.assertEqual(calls, [None])
        self.assertFalse((self.script.parent / "query_000001_attempt1.py").exists())


if __name__ == "__main__":
    unittest.main()
