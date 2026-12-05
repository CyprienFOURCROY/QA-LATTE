# plan_io.py
#
# The validated query plan is the source of truth for a benchmark item: the
# pandas code and the question are both derived from it. It is stored as
# pretty-printed JSON next to the generated script (query_NNNNNN.json).

import json
from pathlib import Path
from typing import Any

from .query_plan_schema import QueryPlan, validate_query_plan


def query_plan_to_dict(plan: QueryPlan | dict[str, Any]) -> dict[str, Any]:
    """Validate and normalize a plan (defaults such as join_type filled in)."""
    if isinstance(plan, dict):
        plan = validate_query_plan(plan)

    return plan.model_dump(mode="json")


def save_query_plan(plan: QueryPlan | dict[str, Any], path: Path) -> Path:
    path = Path(path)

    if path.exists():
        raise FileExistsError(f"Refusing to overwrite existing query plan: {path}")

    text = json.dumps(query_plan_to_dict(plan), indent=2, ensure_ascii=False)
    path.write_text(text + "\n", encoding="utf-8")

    return path


def load_query_plan(path: Path) -> QueryPlan:
    data = json.loads(Path(path).read_text(encoding="utf-8"))

    return validate_query_plan(data)
