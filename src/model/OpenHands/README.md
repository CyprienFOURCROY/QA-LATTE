# OpenHands agent for QA-LATTE

An agent built on the **OpenHands Software Agent SDK**
(https://github.com/OpenHands/software-agent-sdk, docs https://docs.openhands.dev/sdk),
run on the QA-LATTE benchmark by `evaluation/generate_and_execute_openhands.py`.

## Version used

| | |
|---|---|
| Packages | `openhands-sdk` **1.68.0** and `openhands-tools` **1.68.0** (PyPI, released 2026-12-10; latest on PyPI on 2026-12-11) |
| Git | tag `v1.68.0` = commit `ba2d18e0116df7274451156571d9e0f638a13594` |
| Not used | GitHub `main` on 2026-12-11 was `65b1889a874cbf14b8256dac0f16755d56d1fc86` ("Test that a dormant agent server answers only init, probes and server info (#7486)"), 16 commits after `v1.68.0` (fixes, mostly in the agent server, which we do not use); unreleased |
| Python | 3.13 (image `python:3.13-slim`, 3.13.18 at build time); the SDK needs >= 3.12 |

## Files

| Path | What |
|---|---|
| `openhands_sdk-1.68.0/` | the PyPI sdist `openhands_sdk-1.68.0.tar.gz`, extracted, **unmodified** (sha256 `0aa966fe1440261bfd6a9611f4b0b748451db4e09612e45fcef6f2520acbf357`, checked against PyPI) |
| `openhands_tools-1.68.0/` | the PyPI sdist `openhands_tools-1.68.0.tar.gz`, extracted, **unmodified** (sha256 `a21d9ab727a1fdf8aa707eda135e3d274bd32c6478ae74fef33bd7f1746beea6`) |
| `Dockerfile` | ours: `python:3.13-slim` + tmux + the two packages above + `pandas==2.3.3 numpy==2.3.3` (the gold pipeline's pins) |
| `requirements-lock.txt` | ours: `pip freeze` of the built image (all 184 packages, e.g. `litellm==1.108.30`) |
| `qa_latte/run_agent.py` | ours: runs one query inside the container |

`openhands-workspace` and `openhands-agent-server` are not needed: the agent
runs inside our own container with the SDK's local workspace.

## The agent

OpenHands' own default agent, CLI mode
(`openhands.tools.preset.default.get_default_agent(llm, cli_mode=True)`):
tools Terminal (bash, tmux), FileEditor and TaskTracker, plus the built-in
finish tool; the SDK's default system prompt and condenser; no browser.
The model calls the tools with **native tool calling** (LiteLLM), not a text
action format.

Settings we set (everything else is the SDK default):

| Setting | Value | SDK default |
|---|---|---|
| `reasoning_effort` | not sent unless `--reasoning-effort` is given (the model's own default) | `"high"` |
| `temperature` | not sent unless `--temperature` (provider default) | not sent |
| `max_iteration_per_run` | 30 (`--max-iterations`) | 500 |
| `num_retries` | SDK default unless `--num-retries` (rate limits: waits 8-64 s) | 5 |
| workspace | `/workspace` in the container | — |
| confirmation | none (SDK default `NeverConfirm`) | same |
| observability | off (no `LMNR_*`/OTEL variables are set) | same |

Task message (`qa_latte/run_agent.py`, `build_task`): the data are one
`<table>.dta` per table, to load with `pd.read_stata`, code runs with pandas
2.3.3 / numpy 2.3.3, `codebook.md` describes the columns; save the final
answer as `/workspace/result.csv`, then finish; then the question.

Workspace: exactly the one of Spider-Agent's pandas variant (same function,
`build_workspace`): the query's `.dta` files and `codebook.md`.

Isolation: one container per query; the model's commands and files stay in
it. Mounted: `/workspace` (read-write), `/output` (events, summary),
`qa_latte/` (read-only). API keys reach the container as environment
variables (`docker run -e NAME`, never on a command line, never written to a
file).

## Build and run

```bash
docker build -t openhands_qa_latte-image src/model/OpenHands
python3 evaluation/generate_and_execute_openhands.py --model Qwen/Qwen3.5-9B --queries query_000001
python3 evaluation/generate_and_execute_openhands.py --model mistral-small-2603 --reasoning-effort none --workers 1
python3 evaluation/compare_answers.py --version 3 --question-type SQL_TYPE_ALONE \
  --model-name OPENHANDS_QWEN3.5_9B --dataset hh09dta_b2
```

Models: `gpt-*` -> OpenAI (`API_KEY`), `mistral-*` -> Mistral API
(`MISTRAL_AI_API_KEY`), Hugging Face ids -> the router (`HF_TOKEN`,
`HF_BASE_URL`, `--hf-provider` to pin a provider). Rate limits (HTTP 429) are
retried by the SDK (5 retries, 8-64 s).

Outputs: answers in `evaluation/predicted_answers/SQL_TYPE_ALONE/v<N>/OPENHANDS_<MODEL>/`,
trajectories (`<query>_trajectory.json` with every event, `.md` readable) in
`evaluation/saved_python_script/...`, workspaces and raw outputs in
`evaluation/openhands_runs/` (gitignored). Labels: `OPENHANDS_<MODEL>`,
`_NOTHINK` with `--reasoning-effort none`, `_REASONING_<X>` otherwise.

To update the SDK: download the new sdists from PyPI, check their sha256,
replace the two folders, update the Dockerfile paths and this file, rebuild,
regenerate `requirements-lock.txt`.
