"""OpenHands runner (evaluation/generate_and_execute_openhands.py) and the
in-container task text (src/model/OpenHands/qa_latte/run_agent.py).
No API call, no Docker call."""

import importlib.util
import subprocess
import sys
import unittest
import unittest.mock
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evaluation"))
import generate_and_execute_openhands as oh  # noqa: E402

_spec = importlib.util.spec_from_file_location("run_agent", ROOT / "src/model/OpenHands/qa_latte/run_agent.py")
run_agent = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(run_agent)


class RoutingAndLabelsTest(unittest.TestCase):
    def test_route(self):
        self.assertEqual(oh.route("gpt-4.1"), ("gpt-4.1", None, ("OPENAI_API_KEY", "API_KEY")))
        self.assertEqual(oh.route("mistral-small-2603"), ("mistral/mistral-small-2603", None, ("MISTRAL_AI_API_KEY",)))
        self.assertEqual(oh.route("Qwen/Qwen3.5-9B", "parasail"),
                         ("openai/Qwen/Qwen3.5-9B:parasail", "HF_BASE_URL", ("HF_TOKEN",)))
        with self.assertRaises(SystemExit):
            oh.route("unknown-model")

    def test_labels(self):
        self.assertEqual(oh.label_for("Qwen/Qwen3.5-9B"), "OPENHANDS_QWEN3.5_9B")
        self.assertEqual(oh.label_for("mistral-small-2603", "none"), "OPENHANDS_MISTRAL_SMALL_2603_NOTHINK")
        self.assertEqual(oh.label_for("gpt-4.1"), "OPENHANDS_GPT_4.1")
        self.assertEqual(oh.label_for("openai/gpt-oss-120b", "high"), "OPENHANDS_GPT_OSS_120B_REASONING_HIGH")


class AgentEnvTest(unittest.TestCase):
    def test_environment_wins_over_dotenv(self):
        dotenv = {"HF_TOKEN": "token-from-dotenv", "HF_BASE_URL": "https://router.example/v1"}
        local = {"HF_TOKEN": "local", "HF_BASE_URL": "http://host.docker.internal:8089/v1"}
        with unittest.mock.patch.object(oh, "dotenv_values", return_value=dotenv), \
             unittest.mock.patch.dict(oh.os.environ, local):
            env = oh.agent_env("google/gemma-4-E2B-it", None, None, None, 30)
        self.assertEqual(env["QA_LLM_API_KEY"], "local")
        self.assertEqual(env["QA_LLM_BASE_URL"], "http://host.docker.internal:8089/v1")
        self.assertEqual(env["QA_LLM_MODEL"], "openai/google/gemma-4-E2B-it")

    def test_dotenv_used_when_environment_has_no_value(self):
        dotenv = {"HF_TOKEN": "token-from-dotenv"}
        clean = {k: v for k, v in oh.os.environ.items() if k not in ("HF_TOKEN", "HF_BASE_URL")}
        with unittest.mock.patch.object(oh, "dotenv_values", return_value=dotenv), \
             unittest.mock.patch.dict(oh.os.environ, clean, clear=True):
            env = oh.agent_env("Qwen/Qwen3.5-9B", None, None, None, 30)
        self.assertEqual(env["QA_LLM_API_KEY"], "token-from-dotenv")
        self.assertEqual(env["QA_LLM_BASE_URL"], oh.HF_DEFAULT_BASE_URL)


class TaskTextTest(unittest.TestCase):
    def test_task_has_question_data_and_answer_contract(self):
        text = run_agent.build_task("How many households?")
        self.assertIn("How many households?", text)
        self.assertIn('pd.read_stata("<table>.dta")', text)
        self.assertIn("pandas 2.3.3 and numpy 2.3.3", text)
        self.assertIn("/workspace/result.csv", text)
        self.assertIn("codebook.md", text)


class ContainerCommandTest(unittest.TestCase):
    def test_key_is_passed_by_name_only(self):
        calls = []

        def fake_run(cmd, **kwargs):
            calls.append((cmd, kwargs))
            return subprocess.CompletedProcess(cmd, 0, "", "")

        env = {"QA_LLM_API_KEY": "secret-key-value", "QA_LLM_MODEL": "mistral/mistral-small-2603"}
        with unittest.mock.patch.object(oh.subprocess, "run", side_effect=fake_run):
            oh.run_container("query_000001", "OPENHANDS_X", Path("/tmp/ws"), Path("/tmp/out"), env, 60)
        run_cmd, kwargs = next((c, k) for c, k in calls if c[:2] == ["docker", "run"])
        self.assertNotIn("secret-key-value", " ".join(run_cmd))
        self.assertIn("QA_LLM_API_KEY", run_cmd)
        self.assertEqual(kwargs["env"]["QA_LLM_API_KEY"], "secret-key-value")
        self.assertIn(oh.IMAGE, run_cmd)
        self.assertIn("/tmp/ws:/workspace", run_cmd)


class TrajectoryMarkdownTest(unittest.TestCase):
    def test_actions_and_observations_are_rendered(self):
        events = [
            {"kind": "SystemPromptEvent"},
            {"kind": "MessageEvent", "source": "user", "llm_message": {"role": "user", "content": [{"type": "text", "text": "Q?"}]}},
            {"kind": "ActionEvent", "tool_name": "terminal", "thought": [{"type": "text", "text": "List files"}],
             "action": {"kind": "TerminalAction", "command": "ls"}},
            {"kind": "ObservationEvent", "tool_name": "terminal", "observation": {"content": [{"type": "text", "text": "a.dta"}]}},
        ]
        md = oh.trajectory_markdown("query_000001", "Q?", events, {"status": "finished"})
        self.assertIn("Action: terminal", md)
        self.assertIn('"command": "ls"', md)
        self.assertIn("a.dta", md)
        self.assertNotIn("SystemPromptEvent", md)


if __name__ == "__main__":
    unittest.main()
