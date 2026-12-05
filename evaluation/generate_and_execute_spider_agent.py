"""Run the Spider-Agent baseline (Spider 2.0, Lei et al., ICLR 2025) on the
QA-LATTE benchmark.

Two variants of the same agent (src/model/Spider2/methods/spider-agent-lite):

  sql     SPIDER_AGENT_SQL_GPT_4.1     faithful to the paper: the query's tables
                                       in one SQLite file, LOCAL_SYSTEM prompt,
                                       actions Bash/Terminate/CreateFile/EditFile/
                                       LOCAL_DB_SQL (no change to the agent).
  pandas  SPIDER_AGENT_PANDAS_GPT_4.1  ablation: the tables as the original
                                       .dta files (pd.read_stata gives the same
                                       dtypes as for the other agents),
                                       LOCAL_PANDAS_SYSTEM prompt, no LOCAL_DB_SQL
                                       (see src/model/Spider2/CHANGES.md).
                                       Runs made with CSV tables before
                                       2026-12-11: SPIDER_AGENT_PANDAS_CSV_*.

For each query this script builds the agent's workspace (like the official
spider_agent_setup_lite.py does for Spider 2.0-Lite local tasks: the database
plus a Markdown "external knowledge" file, here codebook.md), runs the
agent's own run.py in its Python 3.11 venv, then turns the agent's answer into
the prediction layout of generate_and_execute_semeval.py, so
compare_answers.py works unchanged:

  evaluation/predicted_answers/SQL_TYPE_ALONE/v<N>/<LABEL>/<dataset>/df_<query>.csv
  evaluation/saved_python_script/SQL_TYPE_ALONE/v<N>/<LABEL>/<dataset>/<query>_trajectory.{json,md}

Answer extraction follows the official get_spider2lite_submission_data.py:
the Terminate output is a file path (relative to /workspace) if that file
exists, otherwise a text answer, saved as a one-cell CSV (column "answer").

Run from the repo root with the repo's environment (tables are read with the
same pandas as the gold pipeline); the agent itself runs in .venv-spider-agent:

    python3 evaluation/generate_and_execute_spider_agent.py --variant sql --limit 3
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pandas as pd
from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.pipeline.data_paths import dataset_dir  # noqa: E402  (data folder per version)

EVAL_ROOT = ROOT / "evaluation"
PROCESSED_ROOT = ROOT / "processed"
RAW_DATA_ROOT = ROOT / "raw_data"

AGENT_DIR = ROOT / "src" / "model" / "Spider2" / "methods" / "spider-agent-lite"
AGENT_PYTHON = ROOT / ".venv-spider-agent" / "bin" / "python"
RUNS_ROOT = EVAL_ROOT / "spider_agent_runs"

DEFAULT_MODEL = "gpt-4.1"
# Open-weight models go through the Hugging Face router (HF_TOKEN, HF_BASE_URL
# in .env), via the agent's OpenAI branch and its SPIDER_AGENT_BASE_URL
# override (see src/model/Spider2/CHANGES.md); gpt-* go to OpenAI.
HF_MODELS = ("openai/gpt-oss-", "Qwen/", "meta-llama/")
# Mistral API models (MISTRAL_AI_API_KEY in .env) use the same agent branch,
# pointed at Mistral's OpenAI-compatible endpoint; their per-minute token limit
# is waited out on HTTP 429 (SPIDER_AGENT_RATE_LIMIT_WAITS, see CHANGES.md).
MISTRAL_MODELS = ("mistral-",)
MISTRAL_BASE_URL = "https://api.mistral.ai/v1"
MISTRAL_RATE_LIMIT_WAITS = "12"   # 12 x 10 s: two full rate-limit windows


def label_for(variant: str, model: str) -> str:
    """SPIDER_AGENT_PANDAS_GPT_4.1, SPIDER_AGENT_SQL_GPT_OSS_120B, ..."""
    name = model.split("/")[-1].upper().replace("-", "_").replace("GPT_4", "GPT_4")
    if name.startswith("GPT_") and not name.startswith("GPT_OSS"):
        name = "GPT_" + name[4:].replace("_", ".")
    return f"SPIDER_AGENT_{variant.upper()}_{name}"


def agent_env(model: str, hf_provider: str | None = None) -> dict:
    """Environment of the agent process: the API key (never printed) and,
    for open-weight models, the Hugging Face endpoint and the pinned
    provider (SPIDER_AGENT_MODEL_SUFFIX=":<provider>", appended to the model
    of each request; not to the model name the agent uses for its run and
    Docker container names, which cannot contain ":")."""
    values = dotenv_values(ROOT / ".env")
    if model.startswith(MISTRAL_MODELS):
        key = values.get("MISTRAL_AI_API_KEY")
        if not key:
            sys.exit("No MISTRAL_AI_API_KEY in .env")
        env = {**os.environ, "OPENAI_API_KEY": key, "SPIDER_AGENT_BASE_URL": MISTRAL_BASE_URL,
               "SPIDER_AGENT_RATE_LIMIT_WAITS": MISTRAL_RATE_LIMIT_WAITS}
        env.pop("SPIDER_AGENT_MODEL_SUFFIX", None)
        return env
    if model.startswith(HF_MODELS):
        key = values.get("HF_TOKEN")
        if not key:
            sys.exit("No HF_TOKEN in .env")
        base = values.get("HF_BASE_URL") or "https://router.huggingface.co/v1"
        env = {**os.environ, "OPENAI_API_KEY": key, "SPIDER_AGENT_BASE_URL": base}
        env.pop("SPIDER_AGENT_MODEL_SUFFIX", None)
        env.pop("SPIDER_AGENT_RATE_LIMIT_WAITS", None)
        if hf_provider:
            env["SPIDER_AGENT_MODEL_SUFFIX"] = f":{hf_provider}"
        return env
    key = values.get("OPENAI_API_KEY") or values.get("API_KEY")
    if not key:
        sys.exit("No OPENAI_API_KEY or API_KEY in .env")
    env = {**os.environ, "OPENAI_API_KEY": key}
    env.pop("SPIDER_AGENT_BASE_URL", None)
    env.pop("SPIDER_AGENT_MODEL_SUFFIX", None)
    env.pop("SPIDER_AGENT_RATE_LIMIT_WAITS", None)
    return env

# instance_id prefixes: run.py treats "local*" ids as local SQLite tasks; the
# one-line CoReLaTTe change in run.py maps "local_pandas*" to the pandas variant.
ID_PREFIX = {"sql": "local_", "pandas": "local_pandas_"}

CODE_FAILED_MARKER = "thecodefailed"   # same sentinel as semeval_harness.py

# gpt-4.1 list prices (USD per 1M tokens), for the rough cost estimate only.
PRICE_IN, PRICE_OUT = 2.00, 8.00


# ==================================================
# PATHS
# ==================================================

def pred_root(version: int, label: str, dataset: str) -> Path:
    return EVAL_ROOT / "predicted_answers" / "SQL_TYPE_ALONE" / f"v{version}" / label / dataset


def traj_root(version: int, label: str, dataset: str) -> Path:
    return EVAL_ROOT / "saved_python_script" / "SQL_TYPE_ALONE" / f"v{version}" / label / dataset


# ==================================================
# WORKSPACE
# ==================================================

def build_workspace(row: pd.Series, variant: str, ws_dir: Path, version: int | None = None) -> None:
    """The query's tables, plus codebook.md: SQL variant, one SQLite file
    (pd.read_stata, value labels kept, as in the gold pipeline); pandas
    variant, the .dta files themselves. Not CSV: it would turn the text `ls`
    of ii_portad ('02') into a number like the float32 `ls` of other tables,
    removing the merge error the other agents get. From v4 on the tables have
    no `ls` at all (src/pipeline/data_paths.py)."""
    if ws_dir.exists():
        shutil.rmtree(ws_dir)
    ws_dir.mkdir(parents=True)

    dataset = row["source_dataset"]
    data_dir = dataset_dir(dataset, version)   # v4 on: tables without `ls`
    tables = json.loads(row["tables"])

    if variant == "sql":
        import sqlite3
        with sqlite3.connect(ws_dir / f"{dataset}.sqlite") as con:
            for table in tables:
                pd.read_stata(data_dir / f"{table}.dta").to_sql(table, con, index=False)
    else:
        for table in tables:
            shutil.copy2(data_dir / f"{table}.dta", ws_dir / f"{table}.dta")

    parts = [f"# Codebook of the `{dataset}` tables\n"]
    for name in json.loads(row["text"]):
        table = name.removesuffix("_enriched.txt")
        text = (data_dir / "codebook_json" / name).read_text(encoding="utf-8").strip()
        parts.append(f"## Table `{table}`\n\n{text}\n")
    (ws_dir / "codebook.md").write_text("\n".join(parts), encoding="utf-8")


# ==================================================
# RUN THE AGENT
# ==================================================

def run_agent(instance_id: str, question: str, examples_dir: Path, output_dir: Path,
              model: str, label: str, env: dict, timeout: int) -> tuple[Path, str]:
    """Run the agent's own run.py on one task. Returns (result.json path, log tail)."""
    test_path = examples_dir / f"{instance_id}.jsonl"
    test_path.write_text(json.dumps({"instance_id": instance_id, "question": question}) + "\n",
                         encoding="utf-8")
    experiment_id = f"{model.split('/')[-1]}-{label}"   # as run.py names it
    container = f"{experiment_id}-{instance_id}"
    subprocess.run(["docker", "rm", "-f", container], capture_output=True)

    cmd = [str(AGENT_PYTHON), "run.py", "--model", model, "--suffix", label,
           "--test_path", str(test_path), "--output_dir", str(output_dir),
           "--local_only", "--overwriting"]
    try:
        proc = subprocess.run(cmd, cwd=AGENT_DIR, env=env, capture_output=True,
                              text=True, timeout=timeout)
        tail = (proc.stdout + proc.stderr)[-3000:]
    except subprocess.TimeoutExpired as e:
        out = (e.stdout or b"") + (e.stderr or b"")
        tail = f"TIMEOUT after {timeout} s\n" + out.decode(errors="replace")[-3000:]
    finally:
        subprocess.run(["docker", "rm", "-f", container], capture_output=True)
    return output_dir / experiment_id / instance_id / "spider" / "result.json", tail


# ==================================================
# ANSWER, TRAJECTORY, COST
# ==================================================

def _read_answer_csv(path: Path, rel: str) -> pd.DataFrame:
    try:
        df = pd.read_csv(path)
    except pd.errors.EmptyDataError:
        raise RuntimeError(f"answer file {rel} is empty")
    if df.empty:
        raise RuntimeError(f"answer file {rel} has a header but no rows")
    return df


def extract_answer(result: dict, run_dir: Path) -> tuple[pd.DataFrame, str]:
    """The agent's answer as a DataFrame and where it came from, or raise.

    "terminate": the official rule (get_spider2lite_submission_data.py), the
    Terminate output is a file of the workspace, else a text answer.
    "fallback_result_csv": the agent stopped without Terminate (20 steps used,
    4 unparseable replies, or a repeated action) and left a non-empty
    /workspace/result.csv, the file its prompt tells it to store the answer
    in. An explicit Terminate("FAIL") is never replaced.
    """
    output = (result.get("result") or "").strip()
    if output.upper().startswith("FAIL"):
        raise RuntimeError(f"agent terminated with {output!r}")

    if not output or output.startswith("ERROR"):
        why = (output if output.startswith("ERROR")
               else ("no Terminate action" if not result.get("finished") else "empty Terminate output"))
        fallback = run_dir / "result.csv"
        if not fallback.is_file():
            raise RuntimeError(f"{why} after {result.get('steps')} steps, and no result.csv")
        try:
            return _read_answer_csv(fallback, "result.csv"), "fallback_result_csv"
        except RuntimeError as e:
            raise RuntimeError(f"{why} after {result.get('steps')} steps; fallback: {e}")

    rel = output.removeprefix("/workspace/").removeprefix("/workspace")
    path = run_dir / rel
    if rel and path.is_file():
        if path.suffix.lower() != ".csv":
            raise RuntimeError(f"answer file {rel} is not a CSV")
        return _read_answer_csv(path, rel), "terminate"
    return pd.DataFrame({"answer": [output]}), "terminate"


def record_source(trajs: Path, query: str, source: str) -> None:
    """One row per query in answer_sources.csv: terminate / fallback_result_csv /
    failed, so the strict paper score can be computed without the fallback."""
    path = trajs / "answer_sources.csv"
    df = pd.read_csv(path, dtype=str) if path.exists() else pd.DataFrame(columns=["query", "answer_source"])
    df = pd.concat([df[df["query"] != query], pd.DataFrame([{"query": query, "answer_source": source}])])
    df.sort_values("query").to_csv(path, index=False)


def estimate_tokens(result: dict) -> tuple[int, int]:
    """Rough token count of the run: every step resends the system message
    and the whole history (max_memory_length 25 > max_steps 20)."""
    import tiktoken
    enc = tiktoken.get_encoding("o200k_base")
    n = lambda s: len(enc.encode(s or "", disallowed_special=()))
    history = n(result.get("system_message"))
    tokens_in = tokens_out = 0
    for step in result.get("trajectory", []):
        obs = n("Observation: " + str(step.get("observation")))
        out = n(step.get("response"))
        tokens_in += history + obs
        tokens_out += out
        history += obs + out
    return tokens_in, tokens_out


def write_trajectory(result: dict, path_json: Path, path_md: Path) -> None:
    path_json.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    lines = [f"# {path_json.stem}", "", f"**Task:** {result.get('Task')}", "",
             f"finished={result.get('finished')} steps={result.get('steps')} "
             f"result={result.get('result')!r}", ""]
    for i, step in enumerate(result.get("trajectory", []), 1):
        lines += [f"## Step {i}", "", "**Observation**", "", "```", str(step.get("observation"))[:4000],
                  "```", "", "**Thought**", "", str(step.get("thought")), "", "**Action**", "",
                  "```", str(step.get("action")), "```", ""]
    path_md.write_text("\n".join(lines), encoding="utf-8")


# ==================================================
# MAIN
# ==================================================

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--variant", choices=["pandas", "sql"], default="pandas",
                        help="pandas (default, used for the benchmark) or sql (paper setting)")
    parser.add_argument("--version", type=int, default=3, help="benchmark version (selects the vN folders)")
    parser.add_argument("--queries", nargs="*", default=None,
                        help="query names (query_000013) or indices (13)")
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--timeout", type=int, default=1800, help="seconds per query")
    parser.add_argument("--hf-provider", default=None,
                        help="open-weight models only: pin the Hugging Face router provider (e.g. deepinfra); "
                             "default: the router chooses, possibly a different provider per call")
    parser.add_argument("--model", default=DEFAULT_MODEL,
                        help="gpt-4.1 (OpenAI, default) or an open-weight model on Hugging Face, "
                             "e.g. openai/gpt-oss-120b")
    args = parser.parse_args()

    if not AGENT_PYTHON.exists():
        sys.exit(f"Missing agent venv {AGENT_PYTHON}: see the README section 'Spider-Agent baseline'.")

    env = agent_env(args.model, args.hf_provider)
    label = label_for(args.variant, args.model)
    df = pd.read_csv(PROCESSED_ROOT / f"dataset_query_v{args.version}.csv", dtype=str).fillna("")
    df["query"] = df["python_script_path"].map(lambda p: Path(p).stem)
    if args.queries:
        wanted = {q if q.startswith("query_") else f"query_{int(q):06d}" for q in args.queries}
        df = df[df["query"].isin(wanted)]

    run_base = RUNS_ROOT / f"v{args.version}" / label
    examples_dir, output_dir = run_base / "examples", run_base / "output"
    examples_dir.mkdir(parents=True, exist_ok=True)

    todo = []
    for _, row in df.iterrows():
        pred = pred_root(args.version, label, row["source_dataset"]) / f"df_{row['query']}.csv"
        if pred.exists() and not args.force:
            continue
        todo.append(row)
    if args.limit is not None:
        todo = todo[: args.limit]
    print(f"{label}: {len(todo)} queries to run (model {args.model}"
          f"{', provider ' + args.hf_provider if args.hf_provider else ''})", flush=True)

    totals = []
    for row in todo:
        query, dataset = row["query"], row["source_dataset"]
        instance_id = ID_PREFIX[args.variant] + query
        preds = pred_root(args.version, label, dataset)
        trajs = traj_root(args.version, label, dataset)
        preds.mkdir(parents=True, exist_ok=True)
        trajs.mkdir(parents=True, exist_ok=True)
        pred_path = preds / f"df_{query}.csv"

        started = time.monotonic()
        print("=" * 80, f"\n{query} ({row['bias']}, tables {row['tables']})", flush=True)
        ws_dir = examples_dir / instance_id
        result_path, tail = None, ""
        try:
            build_workspace(row, args.variant, ws_dir, args.version)
            result_path, tail = run_agent(instance_id, row["question"], examples_dir, output_dir,
                                          args.model, label, env, args.timeout)
            if not result_path.exists():
                raise RuntimeError("agent produced no result.json:\n" + tail[-1500:])
            result = json.loads(result_path.read_text(encoding="utf-8"))
            write_trajectory(result, trajs / f"{query}_trajectory.json", trajs / f"{query}_trajectory.md")
            tin, tout = estimate_tokens(result)
            totals.append((time.monotonic() - started, tin, tout, result.get("steps")))
            print(f"steps={result.get('steps')} finished={result.get('finished')} "
                  f"result={str(result.get('result'))[:120]!r}", flush=True)
            cost = f" (~${(tin * PRICE_IN + tout * PRICE_OUT) / 1e6:.3f} at gpt-4.1 prices)" if args.model == "gpt-4.1" else ""
            print(f"~{tin:,} input + {tout:,} output tokens{cost}", flush=True)

            answer, source = extract_answer(result, result_path.parent.parent)
            answer.to_csv(pred_path, index=False)
            record_source(trajs, query, source)
            print(f"Status: success ({source}) -> {pred_path.relative_to(ROOT)} {answer.shape}", flush=True)
        except Exception as e:
            pred_path.write_text(f"{CODE_FAILED_MARKER}\nexplanation_text: {type(e).__name__}: {e}\n",
                                 encoding="utf-8")
            record_source(trajs, query, "failed")
            print(f"Status: failed ({type(e).__name__}: {str(e)[:300]})", flush=True)
        finally:
            shutil.rmtree(ws_dir, ignore_errors=True)   # rebuilt from raw data on demand
        print(f"Elapsed: {time.monotonic() - started:.0f} s", flush=True)

    if totals:
        n = len(totals)
        secs = sum(t[0] for t in totals) / n
        tin = sum(t[1] for t in totals) / n
        tout = sum(t[2] for t in totals) / n
        print("=" * 80)
        cost = f", ~${(tin * PRICE_IN + tout * PRICE_OUT) / 1e6:.3f}" if args.model == "gpt-4.1" else ""
        print(f"Per query (mean of {n}): {secs:.0f} s, ~{tin:,.0f} input + {tout:,.0f} output tokens{cost}")


if __name__ == "__main__":
    main()
