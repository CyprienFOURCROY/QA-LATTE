# QA-LATTE

**QA-LATTE (Question Answering on Large Tables and Text)** is a methodology for building, with the help of AI, benchmarks for tabular question answering enriched with textual context.

QA-LATTE automatically generates benchmark questions, executable solutions, and ground-truth answers from real-world datasets. 
The framework aims to provide a systematic way of evaluating how effectively LLM agents can reason over structured data using relational operations, statistical methods, and multi-step analytical workflows.

Unlike traditional benchmark construction approaches that rely heavily on manual annotation, QA-LATTE generates benchmark instances automatically through structured query plans that can be validated, executed, and reproduced. **The LLM only writes the query plan.** The pandas code, the gold answer *and the question* are all derived from the validated plan by fixed rules, so the question always asks for exactly what the gold answer contains.

The repository also includes pipelines for evaluating agents on the generated benchmarks with several LLMs: a one-prompt baseline derived from the SemEval-8 (ITUNLP) agent, the same baseline with ITUNLP's error-feedback loop, the SemEval-8 agent itself, the OpenHands agent. This evaluation is independent of the benchmark generation step.


## Video overview

[![QA-LATTE in 2 minutes: the task, the methodology, the v3 benchmark and the agent results](docs/qa_latte_overview_poster.png)](https://drive.google.com/file/d/1WS4h0zMmhh0HeomUI4E1oUzgNssxv8Ez/view?usp=sharing)

A 2-minute overview: the task, the plan-first methodology, the prompt generator, a real v3 query, the agent results on v3 (one prompt, loop error, OpenHands), and what comes next. **[Watch it on Google Drive](https://drive.google.com/file/d/1WS4h0zMmhh0HeomUI4E1oUzgNssxv8Ez/view?usp=sharing)**, or download it from this repository: [`docs/qa_latte_overview.mp4`](docs/qa_latte_overview.mp4).

---

# Overview

Tabular reasoning encompasses a broad range of analytical tasks. Some questions require classical database operations such as filtering, joining, grouping, and aggregation. Others require statistical analysis, machine learning techniques, or a combination of both.

For now, QA-LATTE organizes benchmark questions into one category:

* **SQL-Type Queries**

---

# Environment

Every gold and model-generated script is `pandas` code, executed directly
against these library versions -- the pandas/numpy version is therefore
part of the reported result (dtype inference, `NaN` handling, groupby
behavior, and Stata `.dta` parsing can all differ across versions), not
just tooling. Reproduce a result with the exact pins:

```bash
python3 --version   # 3.13.7 -- see .python-version
pip install -r requirements.txt
```

`requirements.txt` pins `pandas` 2.3.3, `numpy` 2.3.3, `openai`, `python-dotenv`,
`Flask`, `pydantic`, `matplotlib`, and `scipy`. The prompts of the evaluation
agents tell the model that the code runs with pandas 2.3.3 and numpy 2.3.3, and
the Docker images of the OpenHands and Spider-Agent runs pin the same versions.

`src/model/semeval8-itunlp/` is a copy of the SemEval-8 ITUNLP agent's code (not
a git submodule); our runners only import from it. Docker is needed for the
OpenHands and Spider-Agent runs (one container per query).

Tests (LLM calls are mocked, no key needed):

```bash
python3 -m unittest discover -s tests
```

## LLM setup

Since v3 the benchmark uses open models served through
[Hugging Face Inference Providers](https://huggingface.co/docs/inference-providers),
an OpenAI-compatible endpoint used with the official `openai` client:

| Role | Model ID | Where it is set |
|---|---|---|
| Write and repair the query plans (v3, v4) | `Qwen/Qwen3.6-27B` | `GENERATION_MODEL` in `versions/vN/generation.py`, `--model` of `SQL_TYPE_Generation.py` |
| Judge predicted vs gold answers | `google/gemma-4-31B-it` | `JUDGE_MODEL`, `--judge-model` of `compare_answers.py` |

v2 plans were written by `gpt-5` and judged by `gpt-5`.

Put the credentials in `.env` (never in code; template in `.env.example`):

```bash
HF_TOKEN=hf_...                                   # Hugging Face access token
HF_BASE_URL=https://router.huggingface.co/v1      # optional, this is the default
API_KEY=sk-...                                    # only for OpenAI models (gpt-*)
MISTRAL_AI_API_KEY=...                            # only for Mistral API models (mistral-small-2603, ...)
HF_GPU_TOKEN=hf_...                               # only for dedicated Inference Endpoints (evaluation/hf_endpoint/)
```

All generation and judge calls go through
`src/model/QA_LATTE/QueryGeneration/SQL_TYPE_ALONE/llm_backend.py`
(`LLMClient`, a drop-in for `openai.OpenAI`): `gpt-*` models go to OpenAI,
everything else to the Hugging Face router. A provider can be forced with a
suffix, e.g. `--model Qwen/Qwen3.6-27B:deepinfra`; by default the router picks.
The backend also

* sets `max_tokens` to the model's full context (`LLM_MAX_TOKENS`, default
  262144; providers clamp it to what the prompt leaves) unless a caller sets a limit;
* keeps only the final answer of reasoning models: Qwen3.6's thinking is
  returned separately by the router and never parsed; any `<think>...</think>`
  left in the content is removed;
* retries HTTP 429, 5xx and dropped connections with exponential backoff
  (`LLM_MAX_RETRIES`, default 5; waits 2, 4, 8, ... s up to 60 s); request
  timeout `LLM_TIMEOUT` (default 7200 s, long thinking can take minutes).

The evaluation agents send `gpt-*` to OpenAI, Mistral model ids (`mistral-*`,
`magistral-*`, `ministral-*`, `codestral-*`, `devstral-*`) to
`https://api.mistral.ai/v1` with `MISTRAL_AI_API_KEY`, and everything else to
the Hugging Face router (`--hf-provider` pins a provider). Models that no
provider serves can be run locally or on a dedicated endpoint (see
[Other ways to serve a model](#other-ways-to-serve-a-model)).

---

## SQL-Type Queries

SQL-Type Queries evaluate an agent's ability to perform reasoning based on relational operations.

Supported operations include:

* Filtering
* Projection
* Aggregation
* Sorting
* Grouping
* Inner Joins
* Left Joins
* Right Joins
* Outer Joins
* Semi-Joins
* Anti-Joins
* Comparison with a scalar computed by a separate branch (e.g. "above the average")

Example:

> Which states contain the largest number of households reporting robberies since 2005?

These questions assess whether an agent can correctly interpret and execute structured data manipulation tasks.


# Benchmark Generation Framework

The benchmark generation process is based on executable query plans.

Each generated benchmark instance follows the same workflow:

```text
Dataset (tables + codebooks + table_metadata.json)
   │
   ▼
Query plan generation (LLM, plan only: no question)
   │
   ▼
Validation ── schema, static semantics, execution checks
   │   └── rejected: the PLAN goes back to the LLM for repair
   ▼
Stored plan (query_NNNNNN.json, the single source of truth)
   ├──▶ pandas code   (deterministic compiler)   ──▶ gold answer
   └──▶ question      (deterministic rules)
```

The plan is the only thing the LLM writes. The code and the question are both
derived from it by fixed rules, so they always describe the same analysis:

* A structured analytical specification (the plan).
* Executable pandas code compiled from it.
* A natural-language question generated from it, equivalent to the code.
* A reproducible ground-truth answer.

The same plan always yields the same question and the same code.

## The query plan

A plan is a DAG of nodes validated by Pydantic (`query_plan_schema.py`), each
node of one of 10 types: `scan`, `filter`, `select`, `join`, `groupby`,
`sort`, `limit`, `semi_join`, `anti_join`, `scalar_filter`. Every input id
must be defined before it is used.

## Checks before a plan is accepted

1. **Static semantics** (`plan_semantics.infer_plan_schema(plan, catalog)`):
   infers, for every node, its columns (kind and lineage) and its cardinality.
   Kinds come from the data and codebooks: categorical (codebook value labels),
   text (string dtype), numeric otherwise. It rejects unknown or dropped
   columns, use before definition, bare names made ambiguous by a join (the
   plan must write `<table>.<column>`), alias clashes, a scalar branch that can
   return several rows, operations that do not fit the column kind (sum, mean,
   ordering on a coded column; `contains` on a number), and a `limit` without
   a defined order. Quality issues: unused nodes, filter values absent from the
   column, counts that cannot vary.
2. **Execution** (`plan_execution.execute_plan`): the plan is compiled
   (`json_to_pandas.compile_query_plan`) and run on the real tables. Rejected:
   runtime errors, a tie at a `sort` + `limit` cut-off (the answer would depend
   on row order; the message lists the nearest `n` that cut between different
   values), an empty answer, a constant metric. Each version can add its own
   checks (v4: see below).
3. **Repair**: a rejected plan goes back to the LLM with the reasons, and the
   LLM must return the complete corrected plan (`--max-repair-attempts`,
   default 2, so at most 3 plans per query). The Python code is never
   repaired. The number of plans tried is stored in the `plan_attempts`
   column, and every plan tried (accepted or not, with its issue codes) in
   `processed/logs/SQL_TYPE_ALONE/vN/plan_attempts.csv`.

The compiler writes the pandas defaults explicitly (`dropna=True, sort=True`
for groupby, `merge(sort=False)`, stable sorts), and `SQL_TYPE_Check_Code.py`
checks that each stored script is exactly what its stored plan compiles to.

## From the plan to the question (deterministic)

`question_from_plan.verbalize_plan(plan, catalog)` walks the validated plan
and writes one natural question equivalent to it, with templates per node type:

* **Columns** are named by their codebook meaning (`TableCatalog.display_name`),
  never by their code. Columns without a unique meaning in their table are
  hidden from the generation prompt, so the LLM cannot pick them.
* **Rows** are named by what one row of the table is (household, crime
  incident, plot of land, ...), from `raw_data/<dataset>/table_metadata.json`
  (row unit, row key, what a row records). Without it the question could not
  say what a count counts.
* **Implicit pandas behaviour is stated** when the data can trigger it: counts
  and means skip missing values, `!=` and `not in` keep them, groupby drops
  missing keys, an inner join drops unmatched rows, a `limit` without a sort
  keeps the data order, a scalar is computed over the whole set before a later
  filter.
* **Order-dependent steps open a scope** ("Out of the first 2 people ..., ...").
* **Coverage check**: every output column of the plan must be asked for by the
  question; otherwise `QuestionCoverageError` is raised and the query is
  dropped before any file is saved.

After a change to these rules, the stored questions are re-phrased without any
API call (plans, code and gold answers are untouched):

```bash
python3 src/pipeline/SQL_TYPE_ALONE/SQL_TYPE_Regenerate_Questions.py --version 4 --dry-run   # show the changes
python3 src/pipeline/SQL_TYPE_ALONE/SQL_TYPE_Regenerate_Questions.py --version 4
```

## Structural biases

Each query is asked to contain one structural pattern that agents often get
wrong (rotated by query index, or forced with `--bias`):

1. `having`: a filter on a groupby's aggregated output;
2. `scalar_filter`: row values compared with a scalar computed by a separate
   branch (e.g. the overall average);
3. `multi_join`: a chain of 2+ real joins across 3 tables;
4. `nested_aggregation` (v2, v3): an aggregate of an aggregate;
5. `join_fanout` (v2, v3): a join key not unique on both sides, so the
   one-to-many side must be aggregated first;
6. `count_column` (v4): a count of a column with missing values, which must
   differ from the number of rows in at least one group (COUNT(column) vs COUNT(*)).

## Reproducibility: one seed per query

Every random choice of a query (which extra tables and how many, how many
nested operations, the example plans and their order in the prompt, the v4
imposed columns) comes from one seed, `query_seed(run_seed, query_index)`.
`--seed` sets the run seed (default: random, printed in the log); each query's
seed is stored in the `seed` column of `processed/dataset_query_vN.csv` and of
`plan_attempts.csv`. A seed rebuilds the exact prompt, not the plan (the
generation model is not deterministic); the plan itself is stored. Do not reuse
the same `--seed` across runs: a query rejected at the end of a run frees its
index, which the next run reuses.

---

# Benchmark versions

Each version has its own prompt and generation code in
`src/pipeline/SQL_TYPE_ALONE/versions/vN/` (`prompt.py`, `generation.py`,
`README.md`; overview in `versions/README.md`), and its own CSV, plans, scripts,
gold answers and logs under `processed/`. The shared core (schema, checks,
compiler, question rules, repair loop, LLM client) is in
`src/model/QA_LATTE/QueryGeneration/SQL_TYPE_ALONE/`.

| Version | Status | Queries | Plans written by | Biases | What changes |
|---|---|---|---|---|---|
| v1 | deleted | - | - | none | original CoReLaTTe-style generation |
| v2 | closed | 16 | `gpt-5` | having, scalar_filter, multi_join, nested_aggregation, join_fanout | plan-first generation, deterministic questions |
| v3 | closed | 400 | `Qwen/Qwen3.6-27B` | same as v2 | open models (generation and judge) |
| v4 | active | 50 | `Qwen/Qwen3.6-27B` | having, scalar_filter, multi_join, count_column | see below |

v4 changes, against the weaknesses found in v3:

* **count_column bias** replaces nested_aggregation (on these one-row-per-household
  tables an inner groupby per household is one row per group, so the
  "aggregate of an aggregate" was the raw value). Checked after execution
  (`versions/v4/checks.py`, issue `count_equals_rows`).
* **Imposed columns**: for every extra table shown to the LLM, one column is
  drawn from the query seed among those with at least 500 recorded values, and
  the plan must use it (checked by the schema, issue
  `schema:required_column_unused`). Stored in the `required_columns` column.
  This spreads the benchmark over many more columns than v3.
* **Column statistics in the prompt** (recorded/missing counts, codes with
  their counts, min/max/mean/median), against absurd thresholds.
* **Tables without `ls`**: `ls` (Individual ID of the respondent) is text in
  `ii_portad` and a float in `ii_ah`/`ii_inr`, and redundant (one row per
  household, same value everywhere), so agents merging on `["folio", "ls"]`
  crashed. v4 reads `raw_data/hh09dta_b2/no_ls/`, built and checked against the
  originals by `versions/v4/build_data.py`. `src/pipeline/data_paths.dataset_dir`
  picks the folder from the version for generation, checks, gold answers, the
  evaluation agents and the viewer.
* **Count wording**: a count of a column with coded answers reads "with an
  answer recorded to "X?"" (answered, whatever the answer); amounts keep "with
  a recorded X" (`QUESTION_OPTIONS = {"answer_counts": True}`).
* join_fanout is dropped from the rotation.

To start a new version, copy the last `vN/` folder to `vN+1/`, set `VERSION`
(and the model) at the top of `generation.py`, change what the version
changes, and describe it in its `README.md` and in `versions/README.md`.

---

# Architecture

```text
src/
├── model/
│   ├── QA_LATTE/QueryGeneration/SQL_TYPE_ALONE/   shared core of the generation
│   ├── baseline_one_prompt_semeval8_itunlp/       one-prompt baseline agent
│   ├── LOOP_ERROR_ITUNLP/                         baseline + error-feedback loop
│   ├── semeval8-itunlp/                           SemEval-8 ITUNLP agent (copy)
│   ├── OpenHands/                                 OpenHands SDK 1.68.0 (vendored), Dockerfile, in-container runner
│   └── spider2_changes/                           our patch to Spider-Agent (upstream not included)
└── pipeline/
    ├── data_paths.py                              which data folder each version reads
    ├── code_checking_utils.py                     CSV / table / execution helpers, plan-code check
    └── SQL_TYPE_ALONE/
        ├── SQL_TYPE_Generation.py                 --version N  ->  versions/vN/generation.py
        ├── SQL_TYPE_Check_Code.py                 recompile + run every stored plan
        ├── SQL_TYPE_creating_gold_answer.py       gold answers
        ├── SQL_TYPE_Regenerate_Questions.py       re-phrase stored questions (no API call)
        └── versions/v2, v3, v4/                   prompt.py, generation.py, README.md
evaluation/   agent runners, LLM judge, metrics, run notes (run.md, local_inference.md)
viewer/       Flask app to browse queries, plans, answers and verdicts
tests/        unit and end-to-end tests (LLM calls mocked)
raw_data/     MxFLS tables, codebooks, table_metadata.json
processed/    benchmark CSVs, plans, compiled scripts, gold answers, logs
docs/         overview video
```

Shared core (`src/model/QA_LATTE/QueryGeneration/SQL_TYPE_ALONE/`):

```text
query_plan_schema.py   Pydantic schema of the plan (10 node types) + DAG checks
extract_llm_output.py  parse the LLM response ({"query_plan": ...})
plan_semantics.py      static checks against the real tables, column kinds and lineage
plan_execution.py      run a plan, post-execution checks
repair_query_json.py   validate (+ execute), else ask the LLM to repair the plan
json_to_pandas.py      deterministic compiler: plan -> pandas code
question_from_plan.py  deterministic rules: plan -> question
plan_io.py             save / load plans
table_metadata.py      what one row of each table is (row units, row keys)
execute_code.py        compile and run a plan
llm_backend.py         one client for OpenAI and Hugging Face models
```

---

# Dataset

The current benchmark uses the **Mexican Family Life Survey (MxFLS)**.

Experiments are conducted on the household survey component of the 2009–2012 wave.

The dataset contains information related to:

* Demographics
* Household income
* Assets
* Agricultural activities
* Land ownership
* Credit
* Economic shocks

Repository location:

```text
raw_data/hh09dta_b2/
├── ii_*.dta               14 Stata tables
├── codebook_json/         codebook per table (column meanings, value labels)
├── code_book.pdf          original codebook
├── table_metadata.json    row unit, row key and record unit of each table
└── no_ls/                 v4 data: ii_portad, ii_ah, ii_inr without `ls` (other files are links)
```

Generation always uses `ii_portad` and draws its extra tables from 8 others,
all one row per household (`folio`). The tables keyed by `folio` + `secuencia`
(`ii_conpor`, `ii_nna1`, `ii_su1`, `ii_vlh1`) are not offered yet.

---

# Running the pipeline (SQL-Type, v4)

```bash
# 1. Generate queries: plan (LLM) -> checks -> code and question (rules)
python3 src/pipeline/SQL_TYPE_ALONE/SQL_TYPE_Generation.py --version 4 --n-queries 5
python3 src/pipeline/SQL_TYPE_ALONE/SQL_TYPE_Generation.py --version 4 --help

# 2. Check that each script is what its plan compiles to, and that it runs
python3 src/pipeline/SQL_TYPE_ALONE/SQL_TYPE_Check_Code.py --version 4

# 3. Gold answers
python3 src/pipeline/SQL_TYPE_ALONE/SQL_TYPE_creating_gold_answer.py --version 4

# v4 data without `ls` (already in the repository; rebuild and check with)
python3 src/pipeline/SQL_TYPE_ALONE/versions/v4/build_data.py --force
```

`SQL_TYPE_Generation.py` requires `--version` and accepts `--n-queries`
(default `1`), `--min-extra-tables`/`--max-extra-tables` (default `2`/`4`,
tables beyond the always-included `ii_portad`, drawn per query), `--model`
(default: the version's model), `--bias` (force one bias for every query
instead of rotating), `--seed` and `--max-repair-attempts` (default `2`). The
number of nested operations asked for is drawn per query in `[1, 3]`.

Each query needs one LLM call to write the plan, plus one call per repair. The
question needs none. Progress (per-query status, timing, running tally and a
final summary) is logged to the console and to
`processed/logs/SQL_TYPE_ALONE/vN/generation_<timestamp>.log`.

Outputs per version:

```text
processed/dataset_query_vN.csv                                    one row per query (question, seed, plan_attempts, ...)
processed/python_script_for_queries/SQL_TYPE_ALONE/vN/            query_NNNNNN.json (plan) + query_NNNNNN.py (code)
processed/gold_answer/SQL_TYPE_ALONE/vN/hh09dta_b2/               df_query_NNNNNN.csv
processed/logs/SQL_TYPE_ALONE/vN/                                 generation logs, plan_attempts.csv
```

The gold stage only processes rows whose `check_if_code_works` is `yes`: run
`SQL_TYPE_Check_Code.py` first for new queries.


# Viewer

A local web app to browse the benchmark: for each query, the question, the
stored plan, the number of plans the LLM needed (and why rejected plans
failed), the compiled code, the gold answer, and, once evaluated, each model's
code, answer and judge verdict. The version is chosen in the page.

```bash
python3 viewer/app.py   # then open http://127.0.0.1:5057
```

---

# Evaluation

**Prerequisite:** every query to evaluate must have passed
`SQL_TYPE_Check_Code.py` and have a gold answer for the same `--version`.
A query without a gold answer is marked `failed: Missing gold answer` by the
judge step and does not count.

Every evaluation script takes `--version N` (default `3`), so predictions, gold
answers and results of different versions never mix (each version restarts
its numbering at `query_000001`). The agents read the same data folder as the
version's gold answers (v4: no `ls`).

## 1. Run an agent

The agents only get the `question` column, never the plan.

| Runner (`evaluation/`) | Agent | Tries per question | Label |
|---|---|---|---|
| `generate_and_execute_baseline_one_prompt.py` | one-prompt baseline (`src/model/baseline_one_prompt_semeval8_itunlp/`): the SemEval-8 ITUNLP agent's first prompt only | 1; a crash is final | `BASELINE_ONE_PROMPT_<MODEL>` |
| `generate_and_execute_loop_error_itunlp.py` | the same baseline + ITUNLP's error-feedback loop (`src/model/LOOP_ERROR_ITUNLP/`): when the code fails, the model gets the failed code, the error and earlier failures | 1 + up to `--max-retries` (default 2) | `LOOP_ERROR_ITUNLP_<MODEL>` |
| `generate_and_execute_semeval.py` | SemEval-8 ITUNLP agent with its repair loop (`src/model/semeval8-itunlp/`) | 1 + up to `--max-retries` (default 2) | `SEMEVAL8_<MODEL>` |
| `generate_and_execute_openhands.py` | OpenHands default agent (Terminal, FileEditor, TaskTracker), in Docker | up to 30 iterations | `OPENHANDS_<MODEL>` |
| `generate_and_execute_spider_agent.py` | Spider-Agent-Lite, in Docker (needs the upstream code, see below) | up to 20 steps | `SPIDER_AGENT_PANDAS_<MODEL>` |

The first three share `evaluation/semeval_harness.py`: the model gets, for
each table of the query, its name, number of rows, columns, dtypes and 3
sample rows, then the codebook text, and must write
`run_query(tables) -> pd.DataFrame`, which the harness runs. OpenHands and
Spider-Agent get a workspace with the query's `.dta` files and a
`codebook.md`, and write their answer to `result.csv`.

```bash
python3 evaluation/generate_and_execute_baseline_one_prompt.py --version 4 --model Qwen/Qwen3.5-9B --thinking off --workers 8
python3 evaluation/generate_and_execute_loop_error_itunlp.py --version 3 --model meta-llama/Llama-3.1-8B-Instruct --max-tokens 8192 --workers 5
python3 evaluation/generate_and_execute_semeval.py --version 3 --model gpt-4.1
python3 evaluation/generate_and_execute_baseline_one_prompt.py --version 3 --model mistral-small-2603 --thinking off --workers 1
```

The label is the prefix + the model name in upper case (e.g. `--model
openai/gpt-oss-20b` -> `BASELINE_ONE_PROMPT_GPT_OSS_20B`); `--thinking
on|off` adds `_THINK`/`_NOTHINK`, `--max-retries` other than 2 adds
`_RETRIES<N>`. Other options: `--hf-provider` (pin a Hugging Face provider),
`--max-tokens`, `--workers` (queries in parallel), `--queries query_000013
query_000014` (only these, even if already done), `--force` (re-run everything). By default
only queries without a prediction are run. The repair runners keep each failed
attempt as `<query>_attempt<N>.py` next to `<query>.py` (the last code).

If the code cannot be produced or crashes, the prediction file holds the
literal `thecodefailed`; the judge step marks it `no` without a judge call, so
failures count against accuracy.

## 2. Judge

Each prediction is compared with its gold answer by an LLM judge
(`--judge-model`, default `google/gemma-4-31B-it`; v2 results were judged by
`gpt-5`), which answers yes/no with an explanation:

```bash
python3 evaluation/compare_answers.py --version 4 --question-type SQL_TYPE_ALONE \
    --model-name BASELINE_ONE_PROMPT_QWEN3.5_9B_NOTHINK --dataset hh09dta_b2
```

A CSV over 60,000 characters is not sent to the judge, and the judge can be
wrong on large tables. Such items are checked by an exact comparison with the
gold answer and the verdict is set by hand: this is called **manual review**.
The results row keeps the hand-set `answer`, and its explanation file starts
with "Manual review (verdict yes|no, set by hand, not by the judge): <reason>",
followed by the judge's original explanation.

## 3. Metrics

```bash
python3 evaluation/compute_metrics.py --version 4 --question-type SQL_TYPE_ALONE \
    --model-name BASELINE_ONE_PROMPT_QWEN3.5_9B_NOTHINK --dataset hh09dta_b2
```

`--pred-folder`, `--gold-folder` and `--dataset-csv` default to the right
`vN` paths. Outputs:

```text
evaluation/results/{question_type}_{model_name}_{dataset}_v{version}_eval.csv
evaluation/results/explanation/{question_type}/{model_name}/v{version}/{dataset}/
evaluation/predicted_answers/{question_type}/v{version}/{model_name}/{dataset}/
evaluation/saved_python_script/{question_type}/v{version}/{model_name}/{dataset}/
```

Every run (model, provider, settings, time, cost, results, manual reviews) is
described in `evaluation/run.md`. Example commands for each step are in
`commands.txt`.

## OpenHands agent

OpenHands Software Agent SDK **1.68.0** (`openhands-sdk` + `openhands-tools`
from PyPI, vendored unmodified in `src/model/OpenHands/`; versions, checksums
and settings in `src/model/OpenHands/README.md`). It is OpenHands' default
agent in CLI mode (Terminal, FileEditor, TaskTracker, finish; native tool
calls through LiteLLM), run in Docker, one container per query, at most 30
iterations and 1800 s per query.

```bash
docker build -t openhands_qa_latte-image src/model/OpenHands
python3 evaluation/generate_and_execute_openhands.py --model Qwen/Qwen3.5-9B --queries query_000001
python3 evaluation/generate_and_execute_openhands.py --model mistral-small-2603 --reasoning-effort none --num-retries 10
```

Options: `--version`, `--hf-provider`, `--reasoning-effort` (not sent by
default), `--temperature`, `--max-iterations`, `--timeout`, `--queries`,
`--force`, `--workers`. Keys are passed to the container with `docker run -e
NAME` only; agent workspaces go to `evaluation/openhands_runs/` (not tracked).

## Spider-Agent

Spider-Agent (Spider 2.0-Lite, local setting), upstream commit `cafb867`.
The upstream repository (2.1 GB) is not included; our changes (pandas variant,
`.dta` tables read with `pd.read_stata`, pandas 2.3.3 in the Docker image,
open-model routing, an upstream parser fix, waits on HTTP 429) are in
`src/model/spider2_changes/` (`spider-agent-lite.patch`, every change and why
in `CHANGES.md`). To restore it:

```bash
git clone https://github.com/xlang-ai/Spider2 src/model/Spider2
git -C src/model/Spider2 checkout cafb867313aab4e674652054198f383cf4018943
git -C src/model/Spider2 apply "$PWD/src/model/spider2_changes/spider-agent-lite.patch"
cp src/model/spider2_changes/CHANGES.md src/model/Spider2/

uv venv --python 3.11 .venv-spider-agent
VIRTUAL_ENV=.venv-spider-agent uv pip install -r src/model/Spider2/requirements-spider-agent-lite.txt
docker build -t spider_agent-image src/model/Spider2/methods/spider-agent-lite/spider_agent/images/spider_agent-image
```

| Variant | Label | Workspace | Tools |
|---|---|---|---|
| `pandas` (default) | `SPIDER_AGENT_PANDAS_<MODEL>` | the query's `.dta` files + `codebook.md` | Bash, CreateFile, EditFile, Terminate |
| `sql` (paper setting, agent unchanged) | `SPIDER_AGENT_SQL_<MODEL>` | one SQLite file + `codebook.md` | the same + `LOCAL_DB_SQL` |

```bash
python3 evaluation/generate_and_execute_spider_agent.py --limit 3              # pandas, first 3 queries, gpt-4.1
python3 evaluation/generate_and_execute_spider_agent.py --model Qwen/Qwen3.5-9B
python3 evaluation/generate_and_execute_spider_agent.py --variant sql
```

Paper settings: 20 steps, temperature 0.5, top_p 0.9. When the agent wrote a
non-empty `/workspace/result.csv` but never called Terminate, the runner uses
that file (`answer_sources.csv` records which answers came from it). The
OpenHands runner reuses this runner's workspace builder. Earlier Spider-Agent
runs are archived outside the tracked files.

Cite the agent as:

```bibtex
@inproceedings{lei2025spider,
  title     = {Spider 2.0: Evaluating Language Models on Real-World Enterprise Text-to-SQL Workflows},
  author    = {Lei, Fangyu and Chen, Jixuan and Ye, Yuxiao and Cao, Ruisheng and Shin, Dongchan and Su, Hongjin and Suo, Zhaoqing and Gao, Hongcheng and Hu, Wenjing and Yin, Pengcheng and Zhong, Victor and Xiong, Caiming and Sun, Ruoxi and Liu, Qian and Wang, Sida and Yu, Tao},
  booktitle = {The Thirteenth International Conference on Learning Representations (ICLR)},
  year      = {2025},
  note      = {arXiv:2411.07763}
}
```

## Other ways to serve a model

The agents only need an OpenAI-compatible endpoint: set `HF_BASE_URL` and
`HF_TOKEN` for the run's process.

* **Locally** with llama.cpp `llama-server`, for models no provider serves
  (Gemma 4 E2B): versions, checksum, commands and thinking settings in
  `evaluation/local_inference.md`. OpenHands reaches it from its container at
  `host.docker.internal`.
* **On a dedicated Hugging Face Inference Endpoint** (vLLM on one GPU), with
  `evaluation/hf_endpoint/`: `create_endpoint.py` (dry run unless `--create`;
  `--model`, `--revision`, `--max-model-len`, `--reasoning-parser`,
  `--gpu-memory-utilization`), `test_endpoint.py`, `pause_endpoint.py`,
  `resume_endpoint.py`, and `run_baseline_on_endpoint.py` (runs the one-prompt
  baseline against it with `HF_GPU_TOKEN`).

---

# Research Objective

The objective of QA-LATTE is to provide a reproducible framework for generating and evaluating tabular reasoning benchmarks for LLM agents.

By supporting SQL reasoning, QA-LATTE enables a more comprehensive evaluation of agent capabilities on structured data.

---

# Citation

If you use this repository in academic work, please cite the associated Master's thesis.
