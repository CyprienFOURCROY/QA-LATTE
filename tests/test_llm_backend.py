"""LLM backend (llm_backend.py): routing, max tokens, thinking removal and
retries with exponential backoff. No network: the OpenAI client is faked.

Run from the repo root:
    python3 -m unittest discover -s tests
"""

import os
import sys
import unittest
import unittest.mock
from pathlib import Path
from types import SimpleNamespace

import httpx
import openai

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.model.QA_LATTE.QueryGeneration.SQL_TYPE_ALONE import llm_backend  # noqa: E402
from src.model.QA_LATTE.QueryGeneration.SQL_TYPE_ALONE.llm_backend import (  # noqa: E402
    GENERATION_MODEL,
    JUDGE_MODEL,
    LLMClient,
    LLMEmptyAnswerError,
    final_answer,
)


def response(content, finish_reason="stop"):
    message = SimpleNamespace(content=content)
    return SimpleNamespace(
        choices=[SimpleNamespace(message=message, finish_reason=finish_reason)],
        usage=SimpleNamespace(completion_tokens=7),
    )


def status_error(cls, code):
    request = httpx.Request("POST", "https://router.huggingface.co/v1/chat/completions")
    return cls(f"HTTP {code}", response=httpx.Response(code, request=request), body=None)


class FakeOpenAI:
    """Replays a script of responses / exceptions and records each request."""

    def __init__(self, script):
        self.script = list(script)
        self.requests = []
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

    def create(self, **request):
        self.requests.append(request)
        item = self.script.pop(0)
        if isinstance(item, Exception):
            raise item
        return item


class BackendTestCase(unittest.TestCase):
    def setUp(self):
        self.env = unittest.mock.patch.dict(os.environ, {"HF_TOKEN": "hf_test", "API_KEY": "sk_test"})
        self.env.start()
        self.sleeps = []
        self.sleep = unittest.mock.patch.object(llm_backend.time, "sleep", self.sleeps.append)
        self.sleep.start()

    def tearDown(self):
        self.env.stop()
        self.sleep.stop()

    def client(self, *script, **kwargs):
        client = LLMClient(**kwargs)
        fake = FakeOpenAI(script)
        client._clients = {"hf": fake, "openai": fake}
        return client, fake


class FinalAnswerTest(unittest.TestCase):
    def test_plain_answer_is_kept(self):
        self.assertEqual(final_answer('\n\n{"query_plan": {}}'), '{"query_plan": {}}')

    def test_think_block_removed(self):
        self.assertEqual(final_answer('<think>try a join...</think>\n{"a": 1}'), '{"a": 1}')

    def test_only_closing_tag(self):
        # Chat templates that open the thinking themselves only emit </think>.
        self.assertEqual(final_answer('let me think\n</think>\n{"a": 1}'), '{"a": 1}')

    def test_unterminated_thinking_has_no_answer(self):
        self.assertEqual(final_answer("<think>still thinking"), "")


class RequestTest(BackendTestCase):
    def test_hf_default_max_tokens_is_the_full_context(self):
        client, fake = self.client(response('{"a": 1}'))
        client.chat.completions.create(model=GENERATION_MODEL, messages=[])
        self.assertEqual(fake.requests[0]["max_tokens"], 262144)
        self.assertEqual(fake.requests[0]["model"], "Qwen/Qwen3.6-27B")

    def test_caller_limit_is_kept_and_translated(self):
        client, fake = self.client(response('{"a": 1}'))
        client.chat.completions.create(model=JUDGE_MODEL, messages=[], max_completion_tokens=2000)
        self.assertEqual(fake.requests[0]["max_tokens"], 2000)
        self.assertNotIn("max_completion_tokens", fake.requests[0])

    def test_openai_request_untouched(self):
        client, fake = self.client(response("ok"))
        client.chat.completions.create(model="gpt-5", messages=[], max_completion_tokens=5000)
        self.assertEqual(fake.requests[0], {"model": "gpt-5", "messages": [], "max_completion_tokens": 5000})

    def test_only_final_answer_reaches_the_caller(self):
        client, _ = self.client(response('<think>hmm</think>{"query_plan": {"nodes": []}}'))
        result = client.chat.completions.create(model=GENERATION_MODEL, messages=[])
        self.assertEqual(result.choices[0].message.content, '{"query_plan": {"nodes": []}}')

    def test_no_final_answer_raises(self):
        client, _ = self.client(response("", finish_reason="length"))
        with self.assertRaisesRegex(LLMEmptyAnswerError, "finish_reason=length"):
            client.chat.completions.create(model=GENERATION_MODEL, messages=[])

    def test_routing(self):
        client = LLMClient()
        self.assertEqual(str(client._client("Qwen/Qwen3.6-27B").base_url).rstrip("/"), "https://router.huggingface.co/v1")
        self.assertEqual(client._client("Qwen/Qwen3.6-27B").api_key, "hf_test")
        self.assertEqual(client._client("gpt-5").api_key, "sk_test")

    def test_missing_token_is_a_clear_error(self):
        with unittest.mock.patch.dict(os.environ, {"HF_TOKEN": ""}):
            with self.assertRaisesRegex(ValueError, "HF_TOKEN"):
                LLMClient()._client(GENERATION_MODEL)


class RetryTest(BackendTestCase):
    def test_429_and_5xx_are_retried_with_exponential_backoff(self):
        client, fake = self.client(
            status_error(openai.RateLimitError, 429),
            status_error(openai.InternalServerError, 503),
            status_error(openai.InternalServerError, 500),
            response("ok"),
        )
        result = client.chat.completions.create(model=GENERATION_MODEL, messages=[])
        self.assertEqual(result.choices[0].message.content, "ok")
        self.assertEqual(len(fake.requests), 4)
        # 2, 4, 8 s, each with +-20% jitter
        for wait, base in zip(self.sleeps, [2, 4, 8]):
            self.assertTrue(0.8 * base <= wait <= 1.2 * base, (wait, base))

    def test_gives_up_after_max_retries(self):
        client, fake = self.client(*[status_error(openai.RateLimitError, 429)] * 3, max_retries=2)
        with self.assertRaises(openai.RateLimitError):
            client.chat.completions.create(model=GENERATION_MODEL, messages=[])
        self.assertEqual(len(fake.requests), 3)

    def test_client_errors_are_not_retried(self):
        client, fake = self.client(status_error(openai.BadRequestError, 400), response("ok"))
        with self.assertRaises(openai.BadRequestError):
            client.chat.completions.create(model=GENERATION_MODEL, messages=[])
        self.assertEqual(len(fake.requests), 1)
        self.assertEqual(self.sleeps, [])

    def test_backoff_is_capped(self):
        client, _ = self.client(*[status_error(openai.InternalServerError, 502)] * 7, response("ok"), max_retries=7)
        client.chat.completions.create(model=GENERATION_MODEL, messages=[])
        self.assertLessEqual(max(self.sleeps), 60 * 1.2)


if __name__ == "__main__":
    unittest.main()
