# Changes to Spider-Agent for QA-LATTE / CoReLaTTe

**Upstream:** https://github.com/xlang-ai/Spider2, commit
`cafb867313aab4e674652054198f383cf4018943` (2026-08-12, "Remove HTML span tags
from news section"), read from the `.git` folder of this copy, which had no
local modification before the changes below (`git status` clean).

**Agent used:** `methods/spider-agent-lite/` only (Spider 2.0-Lite local
setting). spider-agent-snow, -dbt, -tc, BigQuery and Snowflake are not used.

Reference: Lei et al., *Spider 2.0: Evaluating Language Models on Real-World
Enterprise Text-to-SQL Workflows*, ICLR 2025.

`git diff` in this folder shows every change exactly.

## Unchanged

Agent loop (`PromptAgent.run`), action parsing, the `LOCAL_SYSTEM` prompt,
the local action list, LLM call (`models.call_llm`, OpenAI chat completions),
`run.py` defaults: `--max_steps 20`, `--max_memory_length 25`,
`--temperature 0.5`, `--top_p 0.9`, `--max_tokens 2500`; Docker image
`spider_agent-image` built from
`spider_agent/images/spider_agent-image/Dockerfile` (unchanged except pandas and
numpy pinned to 2.3.3, below); answer extraction rule of
`get_spider2lite_submission_data.py` (re-implemented in our runner, below).
The only run option we set is `--model` (`gpt-4.1`, or an open-weight model, see below).

## Changes inside `methods/spider-agent-lite/` (pandas variant only)

The SQL variant (`SPIDER_AGENT_SQL_GPT_4.1`) uses the agent exactly as
published: its tasks have `local_*` ids, which `run.py` already maps to the
`Local` type, `LOCAL_SYSTEM` and `[Bash, Terminate, CreateFile, EditFile,
LOCAL_DB_SQL]`.

The pandas variant (`SPIDER_AGENT_PANDAS_GPT_4.1`, the one used for the
benchmark) is an ablation: same agent, same model and settings, tables given
as the original Stata `.dta` files, no SQL tool.

**Tables as `.dta`, not CSV (2026-12-11).** The pandas variant first gave
each table as a CSV export. That erased a trap every other agent faces: `ls`
is text (`'02'`) in `ii_portad` and float32 in `ii_ah`/`ii_inr`, so a merge
on `ls` raises in the one-prompt baseline and the SemEval agent (their
tables come from `pd.read_stata`), while in CSV both read back as numbers and
the merge works. The workspace now holds the same `.dta` files the gold
pipeline reads, and the prompt says to load them with `pd.read_stata`.
Results made with CSV workspaces are labelled `SPIDER_AGENT_PANDAS_CSV_<MODEL>`.

**pandas 2.3.3 in the Docker image (2026-12-11).** The upstream Dockerfile
installs `pandas` and `numpy` without a version; the image built here had
pandas 3.1.2 / numpy 2.4.6, while the gold answers and the other agents run
on pandas 2.3.3 / numpy 2.3.3 (`requirements.txt`). pandas 3 changes
behaviour (copy-on-write, a `str` dtype for text, removed functions), so the
same code could give another result or error. The Dockerfile now pins
`pandas==2.3.3 numpy==2.3.3` in its `pip install` line (other packages
unchanged, resolved by pip), and the pandas prompt says "The code runs with
pandas 2.3.3 and numpy 2.3.3." (the one-prompt and SemEval-8 prompts say the
same). Python stays 3.11 (the image's base), vs 3.13.7 for the other agents.

| File | What changed | Why |
|---|---|---|
| `run.py` (task type, 1 line + comment) | `local_*` ids starting with `local_pandas` get `task_config['type'] = 'LocalPandas'`; every other id is typed as before. | `run.py` picks the task type from the id prefix; this is the smallest hook that selects the pandas prompt and actions without a new CLI option. `local_pandas*` still starts with `local`, so `--local_only`, workspace copying and `.sqlite` clean-up behave as for local tasks. |
| `spider_agent/agent/agents.py` (import + one `elif` branch, 4 lines) | Type `LocalPandas` uses `LOCAL_PANDAS_SYSTEM` and `[Bash, Terminate, CreateFile, EditFile]` (no `LOCAL_DB_SQL`). | The ablation removes the SQL tool; the branch is a copy of the `Local` branch with only the prompt and the action list changed. |
| `spider_agent/images/spider_agent-image/Dockerfile` (1 line + comment) | `pandas==2.3.3 numpy==2.3.3` instead of unpinned `pandas numpy`. | Same versions as the gold pipeline and the other agents (see above). Affects both variants. |
| `spider_agent/agent/prompts.py` (new constant, existing ones untouched) | Adds `LOCAL_PANDAS_SYSTEM`: a copy of `LOCAL_SYSTEM` with only the SQL-specific sentences rewritten for pandas (diff below). | Without it the prompt would tell the agent to use a database and `LOCAL_DB_SQL`, which the pandas variant does not have. |

Not changed for the pandas variant either: the repeated-action message in
`agents.py` still says "SQL code or Python Code", which already covers both.

### `LOCAL_SYSTEM` vs `LOCAL_PANDAS_SYSTEM`

37 lines; 28 identical, 9 rewritten (all other lines byte-identical).

| Line | `LOCAL_SYSTEM` (original, SQL) | `LOCAL_PANDAS_SYSTEM` (CoReLaTTe, pandas) |
|---|---|---|
| 2 | You are a data scientist proficient in database, SQL and DBT Project. If there are other markdown files in the /workspace directory, you also need to read them, as they may contain useful information for answering your questions. | You are a data scientist proficient in Python and pandas. If there are other markdown files in the /workspace directory, you also need to read them, as they may contain useful information for answering your questions. |
| 7 | Make sure you get valid results, not an empty file. Once the results are stored in `result.csv`, ensure the file contains answer. If it is empty or just table header, it means your SQL query is incorrect! | Make sure you get valid results, not an empty file. Once the results are stored in `result.csv`, ensure the file contains answer. If it is empty or just table header, it means your Python code is incorrect! |
| 12 | # LocalDB-Query # | # LocalStata-Pandas # |
| 13 | First, run `ls` to identify the database, if there is a 'result.csv' in the initial folder, check it, the format of your answer must match it. | First, run `ls` to identify the Stata (.dta) files, one per table, if there is a 'result.csv' in the initial folder, check it, the format of your answer must match it. |
| 14 | Then explore the SQLite/DuckDB database on your own. | Then explore the tables on your own; load each one with `pd.read_stata("<table>.dta")`. The code runs with pandas 2.3.3 and numpy 2.3.3. |
| 15 | I recommend using `LOCAL_DB_SQL` to explore the database and obtain the final answer. | I recommend writing Python scripts with `CreateFile` and running them with `Bash` (`python script.py`) to explore the tables with pandas and obtain the final answer; the script should save the final table to `result.csv`. |
| 16 | Make sure to fully explore the table's schema before writing the SQL query, otherwise your query may contain many non-existent tables or columns. | Make sure to fully explore the table's schema before writing the pandas code, otherwise your code may use many non-existent tables or columns. |
| 17 | Be ready to write multiple SQL queries to find the correct answer. Once it makes sense, consider it resolved and terminate.  | Be ready to write multiple Python scripts to find the correct answer. Once it makes sense, consider it resolved and terminate.  |
| 18 | The final result should be a final answer, not an .sql file, a calculation, an idea, or merely an intermediate step. If it's a table, save it as a CSV and provide the file name. Otherwise, terminate with the answer in text form, not the SQL statement. | The final result should be a final answer, not a .py file, a calculation, an idea, or merely an intermediate step. If it's a table, save it as a CSV and provide the file name. Otherwise, terminate with the answer in text form, not the Python code. |

## Change inside `methods/spider-agent-lite/` (open-weight models, both variants)

| File | What changed | Why |
|---|---|---|
| `spider_agent/agent/models.py` (`call_llm`, OpenAI branch: condition + URL, 2 lines + comment) | The branch used for `gpt*` models also takes `openai/gpt-oss*`, `Qwen/*` and `meta-llama/*` ids, and posts to `$SPIDER_AGENT_BASE_URL/chat/completions` when that variable is set (default, unset: `https://api.openai.com/v1`, as upstream). | To run open-weight models (e.g. `openai/gpt-oss-120b`, `Qwen/Qwen3.5-9B`, `meta-llama/Llama-3.1-8B-Instruct`) through the Hugging Face router, which speaks the same OpenAI chat-completions protocol. Upstream has no such route: `gpt*` is hard-wired to api.openai.com, `qwen`/`Qwen*` goes to Alibaba DashScope, `mistralai` to Together. `Qwen/` (with the slash of a Hugging Face id) does not match DashScope model names (`qwen-max`, ...), so the DashScope branch is unchanged for them; likewise `meta-llama/` does not match upstream's `llama3.1` (DashScope) prefix. The request body, retries, stop handling and parameters (`max_tokens` 2500, `temperature` 0.5, `top_p` 0.9) are the branch's own, unchanged. |

| `spider_agent/agent/models.py` (same branch, request body: 1 line + comment) | The request's `model` gets `$SPIDER_AGENT_MODEL_SUFFIX` appended when that variable is set (e.g. `:deepinfra`); default, unset: the payload as upstream. | To pin the Hugging Face router's provider (`<model>:<provider>`) for open-weight models. Without it the router chooses per call (tested 2026-12-11 for Llama-3.3-70B: CoreWeave, Cloudflare with a 24k context, Amazon Bedrock, Groq). The suffix cannot go into `--model`: `run.py` uses the model name in the run id and the Docker container name, which cannot contain `:`. Set by the runner's `--hf-provider`. |

| `spider_agent/agent/models.py` (same branch condition, 2026-12-11) | Also takes Mistral API ids (`mistral-...`, e.g. `mistral-small-2603` = Mistral Small 4). | The runner points `SPIDER_AGENT_BASE_URL` at `https://api.mistral.ai/v1` and passes `MISTRAL_AI_API_KEY` as `OPENAI_API_KEY`; Mistral's API speaks the same chat-completions protocol (content as a list of text parts is accepted). Upstream sends `mistralai/...` ids to Together; those do not start with `mistral-` and are unchanged. Mistral Small 4 does not reason by default, and the agent sends no reasoning parameter. |
| `spider_agent/agent/models.py` (same branch, after the request: 6 lines + comment, 2026-12-11) | With `SPIDER_AGENT_RATE_LIMIT_WAITS=N`, an HTTP 429 re-sends the identical request (`requests.Session().send(response.request)`) every 10 s, up to N times, before the reply counts as a failed attempt. Default 0 (unset): upstream behaviour. | The Mistral key allows 100,000 tokens per minute and a Spider query sends ~20-70k input tokens over a few steps. Upstream turns a 429 into a failed call (3 tries, then `unknown_error`), after which the agent drops part of its history and parses "unknown_error" as a reply, so a rate limit would change the agent's behaviour, not only its speed. The runner sets N=12 for Mistral models only. |

With `gpt-4.1` all three variables are unset by the runner, so the request is byte-identical to upstream.
Reasoning models on Hugging Face return their reasoning in a separate field
and only the answer in `content`, which is what the agent parses; their
reasoning tokens count toward the 2500 `max_tokens`.

## Bug fix inside `methods/spider-agent-lite/` (both variants)

| File | What changed | Why |
|---|---|---|
| `spider_agent/agent/action.py` (`CreateFile`: second `__repr__` removed, comment added) | The first `__repr__` (unchanged) now applies: `CreateFile(filepath="x.py"):` followed by the code between triple-backtick fences, the layout of the action description in the prompt. | Upstream bug. The class defines `__repr__` twice; Python keeps the second, which writes `CreateFile(filepath='x.py':`, the code between triple single quotes, then `)`. The agent puts every past action into the conversation as `str(action)` (`agents.py`, `_add_message`), so after its first file the model sees its own CreateFile in this layout, copies it, and `CreateFile.parse_action_from_text` rejects it, also after the agent's own triple-quote-to-backtick fallback: "Failed to parse action", and after 4 such replies the run stops. In the first Qwen3.5-9B run (first 100 v3 queries) all 58 unparseable replies were CreateFile in this layout, in 26 of 100 runs; 5 runs ended on it. `EditFile`, `Bash`, `Terminate` and `LOCAL_DB_SQL` already parse back from their own display (checked). The agent loop, the parser and the prompt are unchanged. |

## Files added outside `methods/spider-agent-lite/`

| File | Purpose |
|---|---|
| `src/model/Spider2/CHANGES.md` | this file |
| `src/model/Spider2/requirements-spider-agent-lite.txt` | host dependencies of the agent for a Python 3.11 venv (`.venv-spider-agent/` at the repo root). Upstream spider-agent-lite has no `requirements.txt` although its README refers to one; the list is the third-party modules the agent imports at load time, `openai==1.31.0` pinned as in spider-agent-snow/-dbt. |
| `evaluation/generate_and_execute_spider_agent.py` | runner (below) |

## Runner: `evaluation/generate_and_execute_spider_agent.py`

Per query of `processed/dataset_query_v<N>.csv` (default v3):

1. **Workspace** (`evaluation/spider_agent_runs/v<N>/<LABEL>/examples/<id>/`),
   shaped like the official `spider_agent_setup_lite.py` local tasks
   (`<db>.sqlite` + the task's "external knowledge" Markdown file):
   the query's tables read with `pd.read_stata` (as the gold pipeline does),
   written to `hh09dta_b2.sqlite` (`to_sql`, SQL variant); for the pandas
   variant the `<table>.dta` files themselves are copied (CSV until
   2026-12-11, see above), plus `codebook.md` (the enriched codebook files listed in
   the `text` column). `LOCAL_SYSTEM` already asks the agent to read Markdown
   files in `/workspace`.
2. **Task**: a one-line jsonl `{"instance_id", "question"}`; the question
   column only, no other hint. Ids: `local_query_NNNNNN` (SQL),
   `local_pandas_query_NNNNNN` (pandas).
3. **Run**: the agent's own `run.py --model <model> --suffix <LABEL>
   --local_only --overwriting` in `.venv-spider-agent`, one query per call
   (timeout 1800 s, the Docker container is removed afterwards).
   `OPENAI_API_KEY` is taken from `.env` (`OPENAI_API_KEY`, else `API_KEY`)
   and passed to that process only. For open-weight models (`--model
   openai/gpt-oss-120b`, `Qwen/Qwen3.5-9B`, `meta-llama/Llama-3.1-8B-Instruct`, ...) the process gets
   `OPENAI_API_KEY=$HF_TOKEN` and `SPIDER_AGENT_BASE_URL=$HF_BASE_URL`, and
   with `--hf-provider <name>` also `SPIDER_AGENT_MODEL_SUFFIX=:<name>`.
   Labels: `SPIDER_AGENT_<VARIANT>_<MODEL>`, e.g. `SPIDER_AGENT_PANDAS_GPT_OSS_120B`.
4. **Answer** (rule of `get_spider2lite_submission_data.py`): if the
   `Terminate` output is an existing file in the workspace, that CSV is the
   prediction; otherwise the text is saved as a one-cell CSV, column `answer`
   (upstream names it `output`).
   **Fallback (our addition, outside the agent):** when the agent stops
   without `Terminate` (20 steps used, 4 unparseable replies, or `ERROR:
   Repeated action`) and has left a non-empty `/workspace/result.csv`, that
   file is the prediction. The prompt tells the agent to store its answer in
   `result.csv` and to terminate with that file name, so this is the answer
   it would have returned; upstream counts these runs as having no answer.
   An explicit `Terminate("FAIL")` is never replaced. The source of each
   answer (`terminate`, `fallback_result_csv`, `failed`) is saved in
   `answer_sources.csv` next to the trajectories, so the strict upstream score
   can still be computed. A `FAIL`, a non-CSV or empty/header-only CSV, no
   usable `result.csv`, a crash or a timeout write the `thecodefailed` marker
   with the reason, like `generate_and_execute_semeval.py`.
5. **Outputs**: `evaluation/predicted_answers/SQL_TYPE_ALONE/v<N>/<LABEL>/<dataset>/df_<query>.csv`,
   trajectory (`result.json` of the agent: system message, every thought,
   action and observation) as `<query>_trajectory.json` and a readable
   `<query>_trajectory.md` under `evaluation/saved_python_script/...`.
   Token counts are estimated from the trajectory with tiktoken (the agent
   does not log API usage).

`compare_answers.py` and the gold answers are unchanged. The one-prompt and
SemEval-8 prompts got the same sentence about pandas 2.3.3 / numpy 2.3.3.
