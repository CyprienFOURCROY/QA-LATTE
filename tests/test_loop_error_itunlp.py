"""LOOP_ERROR_ITUNLP (src/model/LOOP_ERROR_ITUNLP/, runner
evaluation/generate_and_execute_loop_error_itunlp.py): the one-prompt
baseline plus ITUNLP's error-feedback loop. No API call."""

import importlib.util
import os
import tempfile
import unittest
import unittest.mock
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(name, path):
    os.environ.setdefault("API_KEY", "test")  # the agent modules build a client at import
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


LOOP = load("loop_error_runner", ROOT / "evaluation" / "generate_and_execute_loop_error_itunlp.py")
SEMEVAL = load("semeval_runner_for_loop_test", ROOT / "evaluation" / "generate_and_execute_semeval.py")
HARNESS = LOOP.harness
import loop_error_agent as loop_agent  # noqa: E402  (paths set by the runners)
import one_prompt_agent as baseline_agent  # noqa: E402
import utilities.agents_modified_for_QA_LATTE as semeval_agent  # noqa: E402

GOOD_CODE = "import pandas as pd\nimport numpy as np\n\ndef run_query(tables):\n    return pd.DataFrame()"


def fake_provider(sent):
    def create(**request):
        sent.update(request)
        message = unittest.mock.Mock(content=GOOD_CODE)
        usage = unittest.mock.Mock(completion_tokens=10)
        usage.completion_tokens_details.reasoning_tokens = 0
        return unittest.mock.Mock(choices=[unittest.mock.Mock(message=message, finish_reason="stop")], usage=usage)
    fake = unittest.mock.Mock()
    fake.chat.completions.create = create
    return fake


class _Env(unittest.TestCase):
    def setUp(self):
        self.env = unittest.mock.patch.dict(os.environ, {"HF_TOKEN": "hf_test", "HF_BASE_URL": "https://router.huggingface.co/v1"})
        self.env.start()

    def tearDown(self):
        self.env.stop()
        semeval_agent._HF_PROVIDER = baseline_agent._HF_PROVIDER = None

    def sent_by(self, agent_module, call):
        sent = {}
        agent_module._HF_PROVIDER = fake_provider(sent)
        with unittest.mock.patch.object(agent_module, "OPENAI_PROVIDER", fake_provider(sent)):
            call()
        return sent


class FirstAttemptIsTheBaselineTest(_Env):
    def test_same_request_as_baseline(self):
        for model, kw in [("meta-llama/Llama-3.1-8B-Instruct", {"max_tokens": 8192}), ("gpt-4.1", {})]:
            loop = self.sent_by(baseline_agent, lambda: loop_agent.get_pandas_code("hh09dta_b2", "How many?", "TABLE: t", model=model, **kw))
            base = self.sent_by(baseline_agent, lambda: baseline_agent.get_pandas_code("hh09dta_b2", "How many?", "TABLE: t", model=model, **kw))
            self.assertEqual(loop, base, model)


class RepairPromptIsITUNLPsTest(_Env):
    """Same repair request as the QA-LATTE version of the ITUNLP agent."""

    def test_one_and_two_failures(self):
        model = "meta-llama/Llama-3.1-8B-Instruct"
        one = [("code A", "KeyError: 'ent'")]
        two = one + [("code B", "ValueError: You are trying to merge on object and float32 columns")]
        for failed, error_code in [(one, one[0]), (two, two)]:
            loop = self.sent_by(baseline_agent, lambda: loop_agent.get_pandas_code(
                "hh09dta_b2", "How many?", "TABLE: t", model=model, failed=failed, max_tokens=8192))
            itunlp = self.sent_by(semeval_agent, lambda: semeval_agent.get_pandas_code(
                "hh09dta_b2", "How many?", "TABLE: t", model=model, error_code=error_code, max_tokens=8192))
            self.assertEqual(loop, itunlp)
            text = loop["messages"][0]["content"]
            self.assertIn(failed[-1][0], text)
            self.assertIn(failed[-1][1], text)
        self.assertIn("Earlier failures", text)
        self.assertIn("code A", text)


class LoopTest(unittest.TestCase):
    BAD = "def run_query(tables):\n    return tables['ii_x_enriched']\n"
    GOOD = "def run_query(tables):\n    return pd.DataFrame({'n': [3]})\n"

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.script = Path(self.tmp.name) / "query_000001.py"

    def tearDown(self):
        self.tmp.cleanup()

    def run_loop(self, codes, max_retries):
        calls = []

        def generate(failed):
            calls.append(failed)
            return HARNESS.ensure_imports(codes[len(calls) - 1])
        log = []
        out = loop_agent.solve_with_repairs(generate, lambda code: HARNESS.execute_generated_code(code, {}),
                                            max_retries, self.script, log)
        return out, calls, log

    def test_repaired_on_second_attempt(self):
        (answer, attempts), calls, log = self.run_loop([self.BAD, self.GOOD], 2)
        self.assertEqual(attempts, 2)
        self.assertEqual(answer["n"].tolist(), [3])
        self.assertIsNone(calls[0])
        self.assertEqual(len(calls[1]), 1)
        self.assertIn("ii_x_enriched", calls[1][0][1])
        self.assertTrue(calls[1][0][1].startswith("KeyError: "))
        self.assertTrue(self.script.with_name("query_000001_attempt1.py").exists())
        self.assertIn("'n': [3]", self.script.read_text())  # <query>.py = the code that worked

    def test_gives_up_after_max_retries(self):
        with self.assertRaises(KeyError):
            self.run_loop([self.BAD, self.BAD, self.BAD], 2)
        self.assertEqual(len(list(Path(self.tmp.name).glob("query_000001_attempt*.py"))), 3)

    def test_zero_retries_is_one_call(self):
        calls = []

        def generate(failed):
            calls.append(failed)
            return HARNESS.ensure_imports(self.BAD)
        with self.assertRaises(KeyError):
            loop_agent.solve_with_repairs(generate, lambda code: HARNESS.execute_generated_code(code, {}), 0, self.script, [])
        self.assertEqual(calls, [None])


class LabelTest(unittest.TestCase):
    def test_labels(self):
        self.assertEqual(LOOP.model_label("meta-llama/Llama-3.1-8B-Instruct"), "LOOP_ERROR_ITUNLP_LLAMA_3.1_8B_INSTRUCT")
        self.assertEqual(LOOP.model_label("meta-llama/Llama-3.1-8B-Instruct", max_retries=3),
                         "LOOP_ERROR_ITUNLP_LLAMA_3.1_8B_INSTRUCT_RETRIES3")
        self.assertEqual(LOOP.model_label("Qwen/Qwen3.5-9B", thinking=False), "LOOP_ERROR_ITUNLP_QWEN3.5_9B_NOTHINK")


if __name__ == "__main__":
    unittest.main()
