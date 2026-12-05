"""Run the OpenHands agent (OpenHands Software Agent SDK 1.68.0) on the QA-LATTE benchmark.

The SDK (openhands-sdk + openhands-tools, PyPI 1.68.0, unmodified) is vendored
in src/model/OpenHands and installed in the Docker image
`openhands_qa_latte-image` (src/model/OpenHands/Dockerfile). For each query
this script

  1. builds the workspace exactly as for Spider-Agent's pandas variant: the
     query's <table>.dta files + codebook.md (same function);
  2. runs one container: src/model/OpenHands/qa_latte/run_agent.py starts
     OpenHands' default agent (CLI mode: Terminal, FileEditor, TaskTracker; no
     browser) on the question, with /workspace and /output mounted; the model
     works with native tool calls, and every command it runs stays inside the
     container;
  3. takes /workspace/result.csv as the answer (the task asks for it) and
     writes it in the layout of the other agents, so compare_answers.py works
     unchanged:

  evaluation/predicted_answers/SQL_TYPE_ALONE/v<N>/OPENHANDS_<MODEL>/<dataset>/df_<query>.csv
  evaluation/saved_python_script/SQL_TYPE_ALONE/v<N>/OPENHANDS_<MODEL>/<dataset>/<query>_trajectory.{json,md}

Models (LiteLLM inside the agent): gpt-* -> OpenAI (API_KEY); mistral-* ->
Mistral API (MISTRAL_AI_API_KEY); ids with a "/" -> Hugging Face router
(HF_TOKEN, HF_BASE_URL; --hf-provider pins the provider). Keys come from .env
and reach the container as environment variables only.

    python3 evaluation/generate_and_execute_openhands.py --model mistral-small-2603 --reasoning-effort none --queries query_000001
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
from dotenv import dotenv_values

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate_and_execute_spider_agent as spider  # noqa: E402  (workspace, answer checks, paths)

ROOT = Path(__file__).resolve().parents[1]
EVAL_ROOT = ROOT / "evaluation"
PROCESSED_ROOT = ROOT / "processed"
OPENHANDS_DIR = ROOT / "src" / "model" / "OpenHands"
AGENT_CODE = OPENHANDS_DIR / "qa_latte"
RUNS_ROOT = EVAL_ROOT / "openhands_runs"

IMAGE = "openhands_qa_latte-image"
OPENHANDS_VERSION = "1.68.0"
LABEL_PREFIX = "OPENHANDS_"
DEFAULT_MAX_ITERATIONS = 30
DEFAULT_TIMEOUT = 1800
MISTRAL_PREFIXES = ("mistral-", "magistral-", "ministral-", "codestral-", "devstral-")
HF_DEFAULT_BASE_URL = "https://router.huggingface.co/v1"
CODE_FAILED_MARKER = spider.CODE_FAILED_MARKER
AGENT_ENV_KEYS = ("QA_LLM_MODEL", "QA_LLM_API_KEY", "QA_LLM_BASE_URL",
                  "QA_REASONING_EFFORT", "QA_TEMPERATURE", "QA_MAX_ITERATIONS", "QA_NUM_RETRIES")


# ==================================================
# MODEL ROUTING AND LABELS
# ==================================================

def route(model: str, hf_provider: str | None = None) -> tuple[str, str | None, tuple[str, ...]]:
    """(LiteLLM model string, base URL, .env key names tried in order)."""
    if model.startswith("gpt-"):
        return model, None, ("OPENAI_API_KEY", "API_KEY")
    if model.startswith(MISTRAL_PREFIXES):
        return f"mistral/{model}", None, ("MISTRAL_AI_API_KEY",)
    if "/" in model:
        suffix = f":{hf_provider}" if hf_provider else ""
        return f"openai/{model}{suffix}", "HF_BASE_URL", ("HF_TOKEN",)
    raise SystemExit(f"Unknown model family: {model} (gpt-*, mistral-* or a Hugging Face id)")


def label_for(model: str, reasoning_effort: str | None = None) -> str:
    """OPENHANDS_MISTRAL_SMALL_2603_NOTHINK, OPENHANDS_QWEN3.5_9B, OPENHANDS_GPT_4.1, ..."""
    name = spider.label_for("pandas", model).removeprefix("SPIDER_AGENT_PANDAS_")
    if reasoning_effort == "none":
        return f"{LABEL_PREFIX}{name}_NOTHINK"
    if reasoning_effort:
        return f"{LABEL_PREFIX}{name}_REASONING_{reasoning_effort.upper()}"
    return LABEL_PREFIX + name


def agent_env(model: str, hf_provider: str | None, reasoning_effort: str | None,
              temperature: float | None, max_iterations: int, num_retries: int | None = None) -> dict:
    """Environment of the docker client process: the agent settings and the key
    (passed to the container with `-e NAME`, so the value is never on a
    command line). A variable already set in the environment wins over .env
    (as load_dotenv in the other runners), e.g. HF_BASE_URL / HF_TOKEN set for
    one run to point the agent at a local server."""
    values = {**dotenv_values(ROOT / ".env"), **os.environ}
    llm_model, base_url_var, key_names = route(model, hf_provider)
    key = next((values.get(k) for k in key_names if values.get(k)), None)
    if not key:
        sys.exit(f"No {' or '.join(key_names)} in .env")
    base_url = (values.get(base_url_var) or HF_DEFAULT_BASE_URL) if base_url_var else ""
    env = {k: v for k, v in os.environ.items() if k not in AGENT_ENV_KEYS}
    env.update(
        QA_LLM_MODEL=llm_model,
        QA_LLM_API_KEY=key,
        QA_LLM_BASE_URL=base_url,
        QA_REASONING_EFFORT=reasoning_effort or "",
        QA_TEMPERATURE="" if temperature is None else str(temperature),
        QA_MAX_ITERATIONS=str(max_iterations),
        QA_NUM_RETRIES="" if num_retries is None else str(num_retries),
    )
    return env


# ==================================================
# ONE QUERY
# ==================================================

def run_container(query: str, label: str, ws_dir: Path, out_dir: Path, env: dict, timeout: int) -> str:
    container = f"openhands-{label}-{query}".lower()
    subprocess.run(["docker", "rm", "-f", container], capture_output=True)
    cmd = ["docker", "run", "--rm", "--name", container,
           "-v", f"{ws_dir}:/workspace", "-v", f"{out_dir}:/output",
           "-v", f"{AGENT_CODE}:/opt/qa_latte:ro", "-e", "OPENHANDS_SUPPRESS_BANNER=1"]
    for k in AGENT_ENV_KEYS:
        cmd += ["-e", k]
    cmd += [IMAGE, "python", "/opt/qa_latte/run_agent.py"]
    try:
        proc = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=timeout)
        return (proc.stdout + proc.stderr)[-3000:]
    except subprocess.TimeoutExpired:
        return f"TIMEOUT after {timeout} s"
    finally:
        subprocess.run(["docker", "rm", "-f", container], capture_output=True)


def _text(parts) -> str:
    if isinstance(parts, list):
        return "".join(p.get("text", "") for p in parts if isinstance(p, dict))
    return str(parts or "")


def trajectory_markdown(query: str, question: str, events: list, summary: dict) -> str:
    lines = [f"# {query}", "", f"**Question:** {question}", "",
             "**Run:** " + ", ".join(f"{k}={summary.get(k)}" for k in
                                     ("status", "actions", "prompt_tokens", "completion_tokens", "cost_usd", "elapsed_s")), ""]
    for i, e in enumerate(events, 1):
        kind = e.get("kind", "?")
        if kind == "ActionEvent":
            thought = _text(e.get("thought"))
            action = {k: v for k, v in (e.get("action") or {}).items() if k != "kind"}
            lines += [f"## {i}. Action: {e.get('tool_name')}", ""]
            if thought.strip():
                lines += [thought.strip(), ""]
            lines += ["```json", json.dumps(action, indent=1, ensure_ascii=False)[:6000], "```", ""]
        elif kind == "ObservationEvent":
            obs = e.get("observation") or {}
            body = _text(obs.get("content")) or json.dumps(obs, ensure_ascii=False)
            lines += [f"## {i}. Observation ({e.get('tool_name')})", "", "```", body[:6000], "```", ""]
        elif kind == "MessageEvent":
            msg = e.get("llm_message") or {}
            lines += [f"## {i}. Message ({msg.get('role') or e.get('source')})", "", _text(msg.get("content"))[:6000], ""]
        elif kind not in ("SystemPromptEvent",):
            lines += [f"## {i}. {kind}", ""]
    return "\n".join(lines)


def solve_query(row: pd.Series, args, label: str, env: dict) -> tuple[str, str, dict]:
    """Returns (query, status line, summary)."""
    query = Path(row["python_script_path"]).stem
    dataset = row["source_dataset"]
    run_dir = RUNS_ROOT / f"v{args.version}" / label / query
    ws_dir, out_dir = run_dir / "workspace", run_dir / "output"
    if run_dir.exists():
        shutil.rmtree(run_dir)
    out_dir.mkdir(parents=True)
    spider.build_workspace(row, "pandas", ws_dir, args.version)
    (out_dir / "task.json").write_text(json.dumps({"question": row["question"]}), encoding="utf-8")

    started = time.time()
    tail = run_container(query, label, ws_dir.resolve(), out_dir.resolve(), env, args.timeout)
    elapsed = time.time() - started
    return collect_result(row, args.version, label, run_dir, tail, elapsed)


def collect_result(row: pd.Series, version: int, label: str, run_dir: Path, tail: str, elapsed: float) -> tuple[str, str, dict]:
    """Turn a finished container run (run_dir/workspace, run_dir/output) into
    the prediction and trajectory files. Also used to save runs whose
    container finished while the runner was stopped."""
    query = Path(row["python_script_path"]).stem
    dataset = row["source_dataset"]
    ws_dir, out_dir = run_dir / "workspace", run_dir / "output"
    summary_path = out_dir / "run_summary.json"
    summary = json.loads(summary_path.read_text()) if summary_path.exists() else {"status": "no_summary", "log_tail": tail}
    events_path = out_dir / "events.json"
    events = json.loads(events_path.read_text()) if events_path.exists() else []

    preds = spider.pred_root(version, label, dataset)
    trajs = spider.traj_root(version, label, dataset)
    preds.mkdir(parents=True, exist_ok=True)
    trajs.mkdir(parents=True, exist_ok=True)
    (trajs / f"{query}_trajectory.json").write_text(
        json.dumps({"question": row["question"], "summary": summary, "events": events}, indent=1), encoding="utf-8")
    (trajs / f"{query}_trajectory.md").write_text(
        trajectory_markdown(query, row["question"], events, summary), encoding="utf-8")

    pred_path = preds / f"df_{query}.csv"
    result = ws_dir / "result.csv"
    try:
        if summary.get("error"):
            raise RuntimeError(f"agent error: {summary['error']}")
        if not result.exists():
            raise RuntimeError(f"no result.csv (status {summary.get('status')}, {summary.get('actions')} actions)")
        answer = spider._read_answer_csv(result, "result.csv")
        answer.to_csv(pred_path, index=False)
        status = f"success ({summary.get('status')}) -> {pred_path.relative_to(ROOT)} {answer.shape}"
    except Exception as e:
        pred_path.write_text(f"{CODE_FAILED_MARKER}\nexplanation_text: {type(e).__name__}: {e}\n", encoding="utf-8")
        status = f"failed ({type(e).__name__}: {e})"
    summary["elapsed_runner_s"] = round(elapsed, 1)
    return query, status, summary


# ==================================================
# MAIN
# ==================================================

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--version", type=int, default=3)
    p.add_argument("--model", required=True, help="gpt-*, mistral-* (Mistral API) or a Hugging Face model id")
    p.add_argument("--hf-provider", default=None, help="Hugging Face models only: pin the inference provider")
    p.add_argument("--reasoning-effort", choices=["none", "low", "medium", "high"], default=None,
                   help="Sent to the model; default: not sent (the model's own default; the SDK's would be 'high'). Label suffix _NOTHINK / _REASONING_<X>.")
    p.add_argument("--temperature", type=float, default=None, help="Default: not sent (provider default, as the SDK).")
    p.add_argument("--max-iterations", type=int, default=DEFAULT_MAX_ITERATIONS, help="Agent iterations per query (SDK default 500).")
    p.add_argument("--num-retries", type=int, default=None, help="LLM retries per call on rate limits / errors (SDK default 5, waits 8-64 s).")
    p.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT, help="Seconds per query (container killed after).")
    p.add_argument("--queries", nargs="+", default=None, help="Only these queries (query_000001 or 1).")
    p.add_argument("--force", action="store_true", help="Re-run queries that already have a prediction.")
    p.add_argument("--workers", type=int, default=1, help="Queries run in parallel (one container each).")
    args = p.parse_args()

    label = label_for(args.model, args.reasoning_effort)
    env = agent_env(args.model, args.hf_provider, args.reasoning_effort, args.temperature, args.max_iterations, args.num_retries)
    if subprocess.run(["docker", "image", "inspect", IMAGE], capture_output=True).returncode != 0:
        sys.exit(f"Docker image {IMAGE} not found: docker build -t {IMAGE} src/model/OpenHands")

    df = pd.read_csv(PROCESSED_ROOT / f"dataset_query_v{args.version}.csv", dtype=str).fillna("")
    df["query"] = df["python_script_path"].map(lambda s: Path(s).stem)
    if args.queries:
        wanted = {q if q.startswith("query_") else f"query_{int(q):06d}" for q in args.queries}
        df = df[df["query"].isin(wanted)]
    if not args.force:
        def done(row):
            return (spider.pred_root(args.version, label, row["source_dataset"]) / f"df_{row['query']}.csv").exists()
        df = df[~df.apply(done, axis=1)]

    print(f"OpenHands SDK {OPENHANDS_VERSION}, image {IMAGE}")
    print(f"Model: {args.model} -> {env['QA_LLM_MODEL']}  (label: {label})")
    print(f"Reasoning effort: {args.reasoning_effort or 'model default (not sent)'}, temperature: "
          f"{'provider default' if args.temperature is None else args.temperature}, max iterations: {args.max_iterations}, "
          f"LLM retries: {args.num_retries if args.num_retries is not None else 'SDK default (5)'}")
    print(f"Queries to run: {len(df)} ({args.workers} in parallel)")
    print("=" * 80)

    rows = [r for _, r in df.iterrows()]
    totals = {"n": 0, "prompt": 0, "completion": 0, "cost": 0.0, "time": 0.0}
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        for query, status, s in pool.map(lambda r: solve_query(r, args, label, env), rows):
            print(f"{query}: actions={s.get('actions')} status={s.get('status')} "
                  f"tokens={s.get('prompt_tokens')}+{s.get('completion_tokens')} cost={s.get('cost_usd')}")
            print(f"Status: {status}")
            print(f"Elapsed: {s.get('elapsed_runner_s')} s")
            print("=" * 80, flush=True)
            totals["n"] += 1
            totals["prompt"] += s.get("prompt_tokens") or 0
            totals["completion"] += s.get("completion_tokens") or 0
            totals["cost"] += s.get("cost_usd") or 0.0
            totals["time"] += s.get("elapsed_runner_s") or 0.0
    if totals["n"]:
        n = totals["n"]
        print(f"Per query (mean of {n}): {totals['time'] / n:.0f} s, {totals['prompt'] / n:,.0f} input + "
              f"{totals['completion'] / n:,.0f} output tokens, ${totals['cost'] / n:.4f} (LiteLLM's estimate)")


if __name__ == "__main__":
    main()
