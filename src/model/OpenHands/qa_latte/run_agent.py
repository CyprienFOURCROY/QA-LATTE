"""Run one QA-LATTE query with the OpenHands agent (inside the Docker image).

Started by evaluation/generate_and_execute_openhands.py, one container per
query. The agent is OpenHands' own default agent in CLI mode
(openhands.tools.preset.default.get_default_agent: Terminal, FileEditor and
TaskTracker tools, the default condenser and system prompt, no browser);
only the LLM settings below are ours.

Inputs
  /workspace           the query's <table>.dta files and codebook.md (read-write)
  /output/task.json    {"question": ...}
  env QA_LLM_MODEL     LiteLLM model string (e.g. mistral/mistral-small-2603,
                       openai/Qwen/Qwen3.5-9B for the Hugging Face router)
  env QA_LLM_API_KEY   API key (never written anywhere)
  env QA_LLM_BASE_URL  OpenAI-compatible endpoint, optional
  env QA_REASONING_EFFORT  none|low|medium|high; empty = the model's default
                       (nothing sent; the SDK's own default would be "high")
  env QA_TEMPERATURE   empty = the provider's default (SDK default)
  env QA_MAX_ITERATIONS    max agent iterations for the query
  env QA_NUM_RETRIES   LLM retries on rate limits / errors; empty = SDK default (5)

Outputs
  /workspace/result.csv     the answer table (written by the agent)
  /output/events.json       every conversation event (model_dump, JSON)
  /output/run_summary.json  status, iterations, tokens, cost, error
"""

from __future__ import annotations

import json
import os
import time
import traceback
from pathlib import Path

WORKSPACE = Path("/workspace")
OUTPUT = Path("/output")

TASK_TEMPLATE = """Answer the question below with the data in {workspace}.

Data
- One Stata file per table (<table>.dta). Load each one with pd.read_stata("<table>.dta"). The code runs with pandas 2.3.3 and numpy 2.3.3.
- codebook.md describes the columns of every table (meanings and value labels). Read it.

Answer
- Save the final answer table as {workspace}/result.csv (CSV with a header row). If the answer is a single value, save a one-row table.
- result.csv must hold the final answer, not an intermediate step.
- When result.csv holds the final answer, finish.

Question
{question}
"""


def build_task(question: str, workspace: Path = WORKSPACE) -> str:
    return TASK_TEMPLATE.format(workspace=workspace, question=question)


def _optional_float(name: str) -> float | None:
    value = os.environ.get(name, "").strip()
    return float(value) if value else None


def main() -> None:
    started = time.time()
    summary: dict = {"status": "not_started"}
    try:
        from pydantic import SecretStr
        from openhands.sdk import LLM, Conversation
        from openhands.tools.preset.default import get_default_agent

        question = json.loads((OUTPUT / "task.json").read_text(encoding="utf-8"))["question"]
        effort = os.environ.get("QA_REASONING_EFFORT", "").strip() or None
        llm = LLM(
            model=os.environ["QA_LLM_MODEL"],
            api_key=SecretStr(os.environ["QA_LLM_API_KEY"]),
            base_url=os.environ.get("QA_LLM_BASE_URL") or None,
            reasoning_effort=effort,
            temperature=_optional_float("QA_TEMPERATURE"),
            usage_id="agent",
            **({"num_retries": int(os.environ["QA_NUM_RETRIES"])} if os.environ.get("QA_NUM_RETRIES") else {}),
        )
        agent = get_default_agent(llm=llm, cli_mode=True)
        conversation = Conversation(
            agent=agent,
            workspace=str(WORKSPACE),
            persistence_dir=str(OUTPUT / "conversation"),
            max_iteration_per_run=int(os.environ.get("QA_MAX_ITERATIONS", "30")),
            visualizer=None,
        )
        summary["status"] = "running"
        try:
            conversation.send_message(build_task(question))
            conversation.run()
        finally:
            state = conversation.state
            events = [e.model_dump(mode="json") for e in state.events]
            (OUTPUT / "events.json").write_text(json.dumps(events, indent=1, default=str), encoding="utf-8")
            metrics = conversation.conversation_stats.get_combined_metrics()
            usage = metrics.accumulated_token_usage
            summary.update(
                status=state.execution_status.value,
                events=len(events),
                actions=sum(1 for e in events if e.get("kind") == "ActionEvent"),
                prompt_tokens=usage.prompt_tokens if usage else None,
                completion_tokens=usage.completion_tokens if usage else None,
                cost_usd=metrics.accumulated_cost,
            )
    except Exception as e:  # the runner reads the summary; never let a crash go unrecorded
        summary["error"] = f"{type(e).__name__}: {e}"
        summary["traceback"] = traceback.format_exc()[-4000:]
    finally:
        summary["elapsed_s"] = round(time.time() - started, 1)
        summary["result_csv"] = (WORKSPACE / "result.csv").exists()
        (OUTPUT / "run_summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
