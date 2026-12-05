# llm_backend.py
#
# The one place that knows which LLM service a model name goes to. Every
# caller (plan generation, plan repair, the answer judge) keeps using the
# OpenAI client interface, `client.chat.completions.create(...)` and
# `response.choices[0].message.content`, so prompts and task logic are
# unchanged; only this layer changes.
#
# Routing:
#   gpt-*            -> OpenAI API, key API_KEY (base URL API_BASE_URL if set)
#   anything else    -> Hugging Face Inference Providers (OpenAI-compatible),
#                       base URL HF_BASE_URL (default https://router.huggingface.co/v1),
#                       key HF_TOKEN. A provider can be forced with a suffix:
#                       "Qwen/Qwen3.6-27B:<provider>"; by default the router picks.
#
# What the backend adds on top of the client:
#   - max tokens: HF requests get max_tokens = LLM_MAX_TOKENS (default 262144,
#     the models' full context; providers clamp it to what the prompt leaves)
#     unless the caller sets a limit itself;
#   - reasoning models (Qwen3.6): only the final answer is returned in
#     message.content. The router already puts the thinking in a separate
#     `reasoning` field; any <think>...</think> left in the content is removed;
#   - retries with exponential backoff on HTTP 429 and 5xx (and dropped
#     connections / timeouts): LLM_MAX_RETRIES attempts after the first
#     (default 5), waits 2, 4, 8, ... s (max 60 s) with jitter.

from __future__ import annotations

import os
import random
import re
import time
from types import SimpleNamespace
from typing import Any

import openai
from openai import OpenAI

# Default models of the v3 benchmark.
GENERATION_MODEL = "Qwen/Qwen3.6-27B"   # writes and repairs the query plans
JUDGE_MODEL = "google/gemma-4-31B-it"   # compares predicted and gold answers

HF_DEFAULT_BASE_URL = "https://router.huggingface.co/v1"
DEFAULT_MAX_TOKENS = 262144

_THINK_BLOCK = re.compile(r"<think>.*?</think>", re.S)


class LLMEmptyAnswerError(RuntimeError):
    """The model returned no final answer (e.g. it spent the whole token
    budget thinking)."""


def is_openai_model(model: str) -> bool:
    return model.startswith("gpt-")


def final_answer(text: str | None) -> str:
    """The final answer of a reasoning model: thinking removed."""
    text = text or ""
    text = _THINK_BLOCK.sub("", text)
    if "</think>" in text:            # opening tag cut off / added by the template
        text = text.rsplit("</think>", 1)[1]
    if "<think>" in text:             # unterminated thinking: no answer after it
        text = text.split("<think>", 1)[0]
    return text.strip()


def _retryable(error: Exception) -> bool:
    if isinstance(error, (openai.RateLimitError, openai.APIConnectionError, openai.APITimeoutError)):
        return True
    if isinstance(error, openai.APIStatusError):
        return error.status_code == 429 or error.status_code >= 500
    return False


class LLMClient:
    """Drop-in for openai.OpenAI: client.chat.completions.create(**request)."""

    def __init__(
        self,
        max_retries: int | None = None,
        backoff_base: float = 2.0,
        backoff_max: float = 60.0,
        timeout: float | None = None,
    ):
        self.max_retries = int(os.getenv("LLM_MAX_RETRIES", "5")) if max_retries is None else max_retries
        self.backoff_base = backoff_base
        self.backoff_max = backoff_max
        self.timeout = float(os.getenv("LLM_TIMEOUT", "7200")) if timeout is None else timeout
        self._clients: dict[str, OpenAI] = {}
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

    def _client(self, model: str) -> OpenAI:
        kind = "openai" if is_openai_model(model) else "hf"
        if kind not in self._clients:
            if kind == "openai":
                key, base_url, name = os.getenv("API_KEY"), os.getenv("API_BASE_URL") or None, "API_KEY"
            else:
                key, base_url, name = os.getenv("HF_TOKEN"), os.getenv("HF_BASE_URL") or HF_DEFAULT_BASE_URL, "HF_TOKEN"
            if not key:
                raise ValueError(f"{name} is not set (needed for model {model!r}); add it to .env")
            # Retries are done here, not by the client, so they are counted once.
            self._clients[kind] = OpenAI(api_key=key, base_url=base_url, max_retries=0, timeout=self.timeout)
        return self._clients[kind]

    def create(self, **request: Any):
        model = request["model"]
        if not is_openai_model(model):
            limit = request.pop("max_completion_tokens", None)
            request.setdefault("max_tokens", limit or int(os.getenv("LLM_MAX_TOKENS", str(DEFAULT_MAX_TOKENS))))

        client = self._client(model)
        attempt = 0
        while True:
            try:
                response = client.chat.completions.create(**request)
                break
            except Exception as error:
                if not _retryable(error) or attempt >= self.max_retries:
                    raise
                wait = min(self.backoff_max, self.backoff_base * 2 ** attempt) * random.uniform(0.8, 1.2)
                status = getattr(error, "status_code", type(error).__name__)
                print(f"[llm_backend] {model}: {status}, retry {attempt + 1}/{self.max_retries} in {wait:.0f} s")
                time.sleep(wait)
                attempt += 1

        choice = response.choices[0]
        answer = final_answer(choice.message.content)
        if not answer:
            tokens = response.usage.completion_tokens if response.usage else "?"
            raise LLMEmptyAnswerError(
                f"{model} returned no final answer (finish_reason={choice.finish_reason}, "
                f"completion_tokens={tokens})"
            )
        choice.message.content = answer
        return response
