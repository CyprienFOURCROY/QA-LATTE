# extract_llm_output.py
#
# The generation LLM returns only {"query_plan": {...}}. The natural-language
# question is derived from the validated plan afterwards, never taken from the
# LLM, so any extra top-level field (in particular "question") is rejected.

import json
from typing import Any


EXPECTED_TOP_LEVEL_KEYS = {"query_plan"}


def parse_llm_json_response(response) -> dict[str, Any]:
    content = response.choices[0].message.content
    return json.loads(content)


def extract_query_plan(output: dict[str, Any]) -> dict[str, Any]:
    if "query_plan" not in output:
        raise KeyError("The LLM output does not contain a 'query_plan' field.")

    unexpected = set(output) - EXPECTED_TOP_LEVEL_KEYS

    if unexpected:
        raise ValueError(
            "The LLM output must contain only 'query_plan'; "
            f"unexpected top-level field(s): {sorted(unexpected)}."
        )

    return output["query_plan"]
