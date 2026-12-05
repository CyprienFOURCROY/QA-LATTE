# Run configurations

## Llama-3.3-70B-Instruct, one-prompt baseline, v3 (2026-12-11)

Label: `BASELINE_ONE_PROMPT_LLAMA_3.3_70B_INSTRUCT`

### What is evaluated

| | |
|---|---|
| Agent | One-prompt baseline derived from SemEval-8 ITUNLP (`src/model/baseline_one_prompt_semeval8_itunlp/one_prompt_agent.py`): one prompt per question, the code is run once, a crash is final (no repair) |
| Runner | `evaluation/generate_and_execute_baseline_one_prompt.py` (harness `evaluation/semeval_harness.py`) |
| Benchmark | `processed/dataset_query_v3.csv`, first 100 rows (query_000001 to query_000135), the same 100 queries as every other v3 model |
| Question given | the `question` column only |
| Context given | for each table of the query: name, number of rows, columns, dtypes, 3 sample rows; then the codebook text files listed in the `text` column (`build_schema_text`) |
| Code contract | `run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame`; `import pandas as pd` / `import numpy as np` added if missing (`ensure_imports`); tables read with `pd.read_stata` from `raw_data/hh09dta_b2/` |

### Model and inference

| | |
|---|---|
| Model | `meta-llama/Llama-3.3-70B-Instruct` (not a reasoning model) |
| Endpoint | Hugging Face Inference Providers router, `HF_BASE_URL` = https://router.huggingface.co/v1, key `HF_TOKEN` (`.env`) |
| Provider | **DeepInfra**, pinned (`--hf-provider deepinfra`, i.e. model `meta-llama/Llama-3.3-70B-Instruct:deepinfra`); context 131,072 tokens; price $0.10 / $0.32 per million input / output tokens (router listing, 2026-12-11) |
| Routing | For this account the Hugging Face router forwards every request to **OpenRouter** (response header `x-inference-provider: openrouter`), which calls the provider; with `:deepinfra` the response names DeepInfra as provider (checked 2026-12-11). |
| Why pinned | The router's automatic choice can fall on Cloudflare, whose context is 24,000 tokens, below the largest prompts of the benchmark (~20-24k tokens). The first attempt, pinned to Parasail, was stopped after 2 queries: Parasail returned 429 "temporarily rate-limited upstream". DeepInfra, Groq, CoreWeave and Amazon Bedrock all answered a test request; DeepInfra is the cheapest of them with the full context. |
| Request | one chat message (role `user`, the prompt), `temperature` 0, `max_tokens` 8192 (cap on the answer, as for Llama-3.1-8B), no thinking switch (none exists for this model) |
| Client | `openai` 2.38.0; timeout 7200 s (`HF_TIMEOUT`); 2 retries of dropped connections (`HF_MAX_RETRIES`) |
| Parallelism | 5 queries at a time (`--workers 5`), one request each |

### Judge

| | |
|---|---|
| Script | `evaluation/compare_answers.py` (unchanged) |
| Judge model | `google/gemma-4-31B-it` (`JUDGE_MODEL`), Hugging Face router, provider chosen by the router |
| Request | gold CSV + predicted CSV + question, JSON answer `{"answer": "yes"/"no", "explanation"}`; `response_format` json_object; max 2000 output tokens; up to 3 attempts per item; HTTP 429/5xx retried by `llm_backend.py` (5 times, 2-60 s backoff) |
| Limits | a CSV over 60,000 characters is not sent to the judge (`comparison_status` failed); a `thecodefailed` prediction is "no" without a judge call |

### Commands

```zsh
# zsh; in bash write $Q instead of ${=Q}
PY=/Library/Frameworks/Python.framework/Versions/3.13/bin/python3   # project Python 3.13.7, not .venv-spider-agent
Q=$($PY -c "import pandas as pd; d=pd.read_csv('processed/dataset_query_v3.csv').head(100); print(' '.join(d.python_script_path.str.extract(r'(query_\d+)')[0]))")

$PY evaluation/generate_and_execute_baseline_one_prompt.py --version 3 \
  --model meta-llama/Llama-3.3-70B-Instruct --hf-provider deepinfra \
  --max-tokens 8192 --workers 5 --queries ${=Q}

$PY evaluation/compare_answers.py --version 3 --question-type SQL_TYPE_ALONE \
  --model-name BASELINE_ONE_PROMPT_LLAMA_3.3_70B_INSTRUCT --dataset hh09dta_b2
```

### Environment

| | |
|---|---|
| Code | git `545f0e1` plus uncommitted changes (SemEval runners split of 2026-12-11) |
| Python | 3.13.7, pandas 2.3.3, numpy 2.3.3, openai 2.38.0 |
| Machine | Apple M4, 24 GB, macOS 15 (only runs the generated code; the model runs at the provider) |
| Time | 2026-12-11 13:29 - 13:37 (DeepInfra run + judge): 19.5 s per query on average (max 41 s), 5 in parallel |
| Cost | ~$0.1-0.2 (estimated from prompt sizes and DeepInfra's price; the runner does not log token counts) |

### Outputs

- code: `evaluation/saved_python_script/SQL_TYPE_ALONE/v3/BASELINE_ONE_PROMPT_LLAMA_3.3_70B_INSTRUCT/hh09dta_b2/`
- answers: `evaluation/predicted_answers/SQL_TYPE_ALONE/v3/BASELINE_ONE_PROMPT_LLAMA_3.3_70B_INSTRUCT/hh09dta_b2/`
- judge: `evaluation/results/SQL_TYPE_ALONE_BASELINE_ONE_PROMPT_LLAMA_3.3_70B_INSTRUCT_hh09dta_b2_v3_eval.csv`

### Results

**69/100**: 68 judged correct by Gemma 4 31B, plus 000132 by **manual
review** (see below). Raw judge file kept outside the repository.

- 000132 (583 rows): the answer was too large for the judge (230,645
  characters, limit 60,000), so the judge gave no verdict. Exact check: same
  583 households, every gold column present with the same values, plus 65
  extra columns from the other tables of the query (the question asks for
  "all their recorded information"). Manual review: "yes", by the rule used
  for the other runs (same rows, every gold column found). The results row
  says so in its explanation file (`query_000132_explanation.txt`, starting
  "Manual review").
- 000020: judged "yes" although the computed columns (average age, total)
  are missing: the answer gives the right 7 households with their raw
  columns. Kept as judged (same pattern as 000055 for other models).
- Judge and strict automatic check agree on the other 98 queries.

Outcomes: 21 scripts crash, 10 run but are wrong, 69 correct. Crashes: 11
merges on `ls` (9 `ValueError` object vs float32, 2 `KeyError: 'ls'`), 9
columns or tables read from the wrong place (`KeyError`), 1 `IndexingError`.

Same 100 queries, same one-prompt agent and judge:

| Model | Correct /100 |
|---|---|
| gpt-oss-20b | 81 |
| gpt-oss-120b (archived 2026-12-12) | 79 |
| Qwen3.5-9B, thinking on (archived 2026-12-12) | 78 |
| **Llama-3.3-70B-Instruct** | **69** |
| Qwen3.5-9B, thinking off | 68 |
| Gemma 4 E2B, thinking on (local) | 38 |
| Llama-3.1-8B-Instruct | 12 |

By bias (Llama-3.3-70B / Llama-3.1-8B / Qwen3.5-9B think / gpt-oss-120b):
having 12/0/14/15 of 22, join_fanout 13/5/17/15 of 18, multi_join
13/1/14/16 of 21, nested_aggregation 16/6/18/16 of 19, scalar_filter
14/0/15/17 of 20.

## One-prompt models, first 100 v3 queries (judge Gemma, with manual review)

| One-prompt model | Correct | Crashes | `ls` crashes | Correct when the code ran |
|---|---|---|---|---|
| gpt-oss-20b | 81 | 9 | 8 | 81/91 |
| Llama-3.3-70B-Instruct | 69 | 21 | 11 | 69/79 |
| Qwen3.5-9B, no thinking | 68 | 23 | 6 | 68/77 |
| Mistral Small 4 (`mistral-small-2603`), no reasoning | 56 | 37 | 29 | 56/63 |
| Gemma 4 E2B (local) | 38 | 42 | 7 | 38/58 |
| Llama-3.1-8B-Instruct | 12 | 78 | 3 | 12/22 |

The Qwen3-Coder-Next (66), Qwen3-Coder-30B-A3B-Instruct (56) and
Nemotron-3.5-Lightning-30B-A3B (85) runs were archived on 2026-12-11 (no longer
followed): their files and their sections of this file are in `archive/`
(gitignored, same folder layout as the repo; `archive/run_archived.md`).
Spider-Agent + Llama-3.1-8B (CSV, 1/100) was archived the same day: files,
including its agent workspaces, in `archive/evaluation/`; it had no section
here.
All Spider-Agent runs (Qwen3.5-9B `.dta` 85 and CSV 87, Llama-3.3-70B CSV
10/20, the stopped Mistral Small 4 run, the gpt-4.1 / gpt-oss-120b tests)
were archived on 2026-12-12; their sections of this file are in
`archive/run_archived.md`. The Spider-Agent code stays (the OpenHands runner
uses its workspace builder).
One prompt + gpt-oss-120b (79/100, 156/200) and one prompt + Qwen3.5-9B
"thinking" (`BASELINE_ONE_PROMPT_QWEN3.5_9B`, 78/100, 142/200) were archived
on 2026-12-12 (user: keep only Qwen no-thinking for the one-prompt baseline):
files in `archive/evaluation/`, their table rows in `archive/run_archived.md`.
Comparison tables inside other sections still show them, marked "archived".

`ls` crashes = the answer is a crash on `ls`: a merge on `ls` with text vs
float32 columns, or `KeyError` on `ls` (a join on `ls` with a table that has
none, or after a merge renamed it `ls_x`/`ls_y`). 32 of the 100 queries give
an `ls` crash to at least one of these 8 models; 000118 to all 8.

## Mistral Small 4, no reasoning, one-prompt baseline, v3 (2026-12-11)

Label: `BASELINE_ONE_PROMPT_MISTRAL_SMALL_2603_NOTHINK`

| | |
|---|---|
| Agent | one-prompt baseline, prompt with the pandas 2.3.3 / numpy 2.3.3 sentence |
| Model | `mistral-small-2603` (Mistral Small 4; aliases `mistral-small-latest`, `magistral-small-latest`), **Mistral's own API** (`https://api.mistral.ai/v1`, key `MISTRAL_AI_API_KEY` in `.env`); not on the Hugging Face router; context 262,144 |
| Reasoning | off: `--thinking off` sends `reasoning_effort: "none"` (the model's default is also no reasoning: 0 reasoning tokens in a test call; `"high"` turns it on); every answer had 0 reasoning tokens (the agent raises otherwise) |
| Request | `--max-tokens 8192`, temperature 0, **1 worker**, `HF_MAX_RETRIES=10` |
| Rate limit | the key allows 100,000 tokens per minute (`x-ratelimit-limit-tokens-minute`) and Mistral sends no `Retry-After`. A first run with 3 workers and 2 retries lost 13 of its first 20 queries to HTTP 429; it was stopped and fully re-run (`--force`); log kept outside the repository. Re-run: 0 rate-limit failures |
| Benchmark | first 100 rows of `processed/dataset_query_v3.csv` |
| Judge | `google/gemma-4-31B-it`; no manual review (000130 and 000132 crashed) |
| Time | 9 min 22 s for the 100 (18:30:22 - 18:39:44) |

Code: the one-prompt and SemEval-8 agents route Mistral model ids
(`mistral-`, `magistral-`, `ministral-`, `codestral-`, `devstral-`) to
Mistral's API with the open-model request (`max_tokens`, `temperature`,
`reasoning_effort`); `--hf-provider` is ignored for them. Test
`test_mistral_request`; `BaselineIsTheAgentsFirstPromptTest` covers it.

```zsh
HF_MAX_RETRIES=10 $PY evaluation/generate_and_execute_baseline_one_prompt.py --model mistral-small-2603 --thinking off --max-tokens 8192 --workers 1 --force --queries ${=Q}
$PY evaluation/compare_answers.py --version 3 --question-type SQL_TYPE_ALONE \
  --model-name BASELINE_ONE_PROMPT_MISTRAL_SMALL_2603_NOTHINK --dataset hh09dta_b2
```

### Results

**56/100** (judge Gemma). 37 crashes, 29 on
`ls`: 22 merges with `on=["folio", "ls"]` (text vs float32) and 7
`KeyError: 'ls'` (joins on `ls` with a table that has none: ii_nna, ii_in,
ii_crh; or after a merge on `folio` that renamed it `ls_x`/`ls_y`). Other 8:
1 NameError (`df_se`), 7 KeyErrors on columns read from a table that does not
have them (crh02_1 x3, su237, vlh04, vlh03, se01d). 56/63 when the code ran.
By bias (of 22/18/21/19/20): having 10, join_fanout 8, multi_join 12,
nested_aggregation 14, scalar_filter 12. Strict automatic check 51/100; the 5
judge-only "yes" give state names instead of `ent` codes (accepted).

## Mistral Small 4, OpenHands agent (SDK 1.68.0), v3 (2026-12-12)

Label: `OPENHANDS_MISTRAL_SMALL_2603_NOTHINK`

| | |
|---|---|
| Agent | OpenHands Software Agent SDK 1.68.0 default agent, CLI mode (Terminal, FileEditor, TaskTracker, finish; default system prompt and condenser; native tool calls); `src/model/OpenHands/` (README there), image `openhands_qa_latte-image` (Python 3.13, pandas 2.3.3, numpy 2.3.3), one container per query |
| Workspace | Spider pandas workspace: the query's `.dta` files + `codebook.md`; the task asks for `/workspace/result.csv` |
| Model | `mistral-small-2603` via LiteLLM `mistral/` (Mistral API, `MISTRAL_AI_API_KEY`; new key of 2026-12-12 00:02, 100,000 tokens and 100 requests per minute) |
| Settings | `--reasoning-effort none` (0 reasoning tokens), temperature not sent (provider default), max 30 iterations, `--num-retries 10`, 1 worker, timeout 1800 s |
| Benchmark | first 100 rows of `processed/dataset_query_v3.csv` |
| Judge | `google/gemma-4-31B-it`; manual review: 000130 (yes), 000132 (yes) |
| Time | 42 min for the 100 (00:04:53 - 00:47:36), 26 s and ~11 tool calls per query (max 30), ~185k input + 2.9k output tokens, ~$0.007 per query (LiteLLM's estimate) |

```zsh
$PY evaluation/generate_and_execute_openhands.py --model mistral-small-2603 --reasoning-effort none --num-retries 10 --workers 1 --queries ${=Q}
$PY evaluation/compare_answers.py --version 3 --question-type SQL_TYPE_ALONE \
  --model-name OPENHANDS_MISTRAL_SMALL_2603_NOTHINK --dataset hh09dta_b2
```

### Results

**79/100** (judge Gemma 77 + manual review 000130: identical to the gold,
judge said no; 000132: over the 60k-char limit, same 583 households, all 69
gold columns with identical values + 64 extra). Raw judge file kept outside
the repository. 98 answers: 000013 used the 30 iterations without `result.csv`;
000116 wrote a header-only `result.csv`. No rate-limit failure.

| Mistral Small 4 (no reasoning) | Correct /100 |
|---|---|
| **OpenHands agent** | **79** |
| One prompt | 56 |
| Spider-Agent (stopped after 19: two actions per reply) | — |

vs one prompt: 34 right only with OpenHands, 11 only with one prompt. Of the
37 one-prompt crashes, 31 are right here (24 of the 29 `ls` crashes). 13 runs
hit an `ls` error (merge text vs float32 or `KeyError 'ls'`) and 12 of them
ended right: the agent reads the error and changes the join. For reference on
the same 100: Spider-Agent + Qwen3.5-9B (`.dta`) 85, one prompt gpt-oss-20b 81.
By bias (OpenHands / one prompt / Spider Qwen, of 22/18/21/19/20): having
16/10/18, join_fanout 14/8/17, multi_join 17/12/18, nested_aggregation
17/14/17, scalar_filter 15/12/15. Strict automatic check 52/100: most
judge-only "yes" give decoded labels (state names, "Yes", "Safe") for coded
columns, accepted as for every model; 000080 omits its two constant group
columns (judge: yes, kept).

## Qwen3.5-9B, OpenHands agent (SDK 1.68.0), v3 (2026-12-12)

Label: `OPENHANDS_QWEN3.5_9B`. Same agent, image and workspace as the
OpenHands + Mistral run above. Model `Qwen/Qwen3.5-9B` via LiteLLM `openai/`
on the Hugging Face router, provider not pinned and thinking left at the
model's default (on), as in the Spider-Agent Qwen runs; temperature not sent,
max 30 iterations, SDK retries (5), 4 workers (`--force`: the smoke-test
query_000001 was re-run). 13 min for the 100 (00:55:10 - 01:08:29), 30 s per
query, ~147k input + 2.7k output tokens, ~$0.012 per query (LiteLLM's
estimate). Judge Gemma; manual review 000130 (yes), 000132 (yes).

```zsh
$PY evaluation/generate_and_execute_openhands.py --model Qwen/Qwen3.5-9B --workers 4 --force --queries ${=Q}
```

### Results

**87/100** (judge 85 + manual review 000130: identical to the gold; 000132:
over the 60k-char limit, same 583 households, all 69 gold columns + 65
extra). 98 answers: 000076 stopped by the SDK's stuck detector after 13 tool
calls; 000116 header-only `result.csv` (as OpenHands + Mistral).

| Qwen3.5-9B | Correct /100 |
|---|---|
| **OpenHands agent** | **87** |
| Spider-Agent, `.dta` + pandas 2.3.3 | 85 |
| One prompt, thinking (archived 2026-12-12) | 78 |

vs Spider-Agent `.dta`: 8 right only with OpenHands (000013, 31, 74, 102,
104, 118, 128, 132; 5 of them had no answer with Spider), 6 only with Spider
(000009, 53, 56, 60, 91, 125). vs one prompt: 15 / 6. Wrong: 000001, 9, 27,
47, 53, 56, 60, 67, 76, 90, 91, 116, 125. By bias (OpenHands / Spider / one
prompt, of 22/18/21/19/20): having 17/18/14, join_fanout 15/17/17,
multi_join 20/18/14, nested_aggregation 18/17/18, scalar_filter 17/15/15.
Strict automatic check 60/100 (22 judge-only "yes" are state names instead of
`ent`; 000002, 12, 22, 32 decoded labels; 000020 "all recorded information"
without the average age, as for the other models).

## All 200 v3 queries (2026-12-12)

Second 100 (rows 101-200 of `processed/dataset_query_v3.csv`, query_000137 -
query_000263; 22 having, 17 join_fanout, 20 multi_join, 17
nested_aggregation, 24 scalar_filter) run for every model in `evaluation/`
except Gemma 4 E2B (local), with the settings of its first-100 run (one prompt:
gpt-oss 5 workers; Llama-3.1-8B `--max-tokens 8192`; Llama-3.3-70B deepinfra
8192; Qwen3.5-9B unpinned defaults, 8 workers; Qwen no-think `--thinking off
--hf-provider parasail`; Mistral `--thinking off --max-tokens 8192`, 1 worker,
`HF_MAX_RETRIES=10`; OpenHands as above). 01:42 - 02:37, five parallel streams
(both Mistral runs one after the other: shared token limit). Judge Gemma per
run; it skips queries already judged, so the first 100 (and their manual
reviews) are unchanged.

| Model | First 100 | Second 100 | **Total /200** | Crashes /200 |
|---|---|---|---|---|
| OpenHands + Qwen3.5-9B (see the routing note) | 87 | 90 | **177** | 3 |
| OpenHands + Mistral Small 4, no reasoning | 79 | 87 | **166** | 3 |
| One prompt + gpt-oss-20b | 81 | 82 | **163** | 17 |
| One prompt + Llama-3.3-70B | 69 | 70 | **139** | 37 |
| One prompt + Qwen3.5-9B, no thinking | 68 | 64 | **132** | 42 |
| One prompt + Mistral Small 4, no reasoning | 56 | 55 | **111** | 66 |
| One prompt + Llama-3.1-8B | 12 | 20 | **32** | 140 |
| One prompt + Gemma 4 E2B (local) | 38 | not run | — | — |

(For OpenHands, "crashes" = no answer file.) By bias /200 (having 44,
join_fanout 35, multi_join 41, nested_aggregation 36, scalar_filter 44):
OpenHands Qwen 35/31/39/33/39, OpenHands Mistral 33/30/34/33/36, gpt-oss-20b
37/32/31/33/30.

One prompt + gpt-oss-120b (156) and one prompt + Qwen3.5-9B "thinking" (142)
were archived on 2026-12-12; their rows are in `archive/run_archived.md`.

Manual review, second 100 (raw judge files kept outside the repository): yes for 000151 (gpt-oss-120b, now archived; gpt-oss-20b), 000201
(gpt-oss-20b, Mistral one prompt, OpenHands Mistral), 000164 (OpenHands Qwen):
same rows and values, correctly sorted, only rows with equal sort values in
another order than the gold; yes for 000177 (Qwen no-think, OpenHands
Mistral): same 129 households, all 128 gold columns identical + extra
columns; no for 000162 (Llama-3.3-70B): over the judge's 60k-char limit,
3,033 rows vs 229. Judge kept: 000215 (gpt-oss-20b: right 10 households, not
sorted by age, as 000069 earlier) and 000189 (Llama-3.1-8B: sorted by state
code, not by the average the question asks for).

Prompt note: the one-prompt runs of the second 100 include the sentence "The
code runs with pandas 2.3.3 and numpy 2.3.3." (added 2026-12-11); the first
100 of gpt-oss, Qwen, Llama and Gemma were run before it.

**Routing note (Qwen3.5-9B unpinned).** Without `--hf-provider` the router now
sends most Qwen3.5-9B calls to PrimeIntellect, which answers without thinking
(0 reasoning tokens; DeepInfra thinks: 946 on the same question, test
2026-12-12). The one-prompt "thinking" run (now archived) of the second 100 took 3 s per
query (median; no-think run: 9 s), i.e. it mostly did not think, unlike its
first 100 (answers up to 220k thinking tokens): its 64 is not a thinking
score. OpenHands + Qwen: 12% of tool calls came with reasoning on the first
100, ~0% on the second. Thinking runs need a pinned provider that thinks
(Parasail, as the v2 thinking run).


## Gemma 4 E2B (local), OpenHands agent (SDK 1.68.0), first 60 v3 (2026-12-12)

Label: `OPENHANDS_GEMMA_4_E2B_IT`. Same agent, image and workspace as the
other OpenHands runs; the model is the local llama-server of the one-prompt
Gemma run (same Q8_0 file, build b11669, `-c 131072 -np 2`, 2 slots x 65,536
tokens, thinking on by `--reasoning auto`; see `local_inference.md`). The
container reaches it at `host.docker.internal:8089` (server bound to
127.0.0.1; Docker Desktop forwards). llama-server parses Gemma's native tool
calls (checked from the container before the run).

```zsh
HF_BASE_URL=http://host.docker.internal:8089/v1 HF_TOKEN=local caffeinate -i \
  $PY evaluation/generate_and_execute_openhands.py --model google/gemma-4-E2B-it \
  --workers 2 --timeout 3600 --queries ${=Q}
```

- The runner now lets variables already set in the environment win over
  `.env` (as the other runners), so `HF_BASE_URL` / `HF_TOKEN=local` point it
  at the local server and the real token is not sent.
- `--timeout 3600` (other OpenHands runs: 1800) so that the 30-iteration cap,
  not the clock, ends the slow local runs.
- Stopped at 60 queries at the user's request (first 60 rows of
  `dataset_query_v3.csv`, query_000001 - query_000081). The run was paused
  once (runner process stopped, in-flight containers left to finish, saved
  with `collect_result`); query_000078 was still running past its 3600 s
  while the runner was stopped and was killed and recorded as a timeout (no
  `result.csv` written). The Mac idle-slept 13:38 - 14:19 during the run
  (only the time is affected); `caffeinate` now wraps such runs.
- 11:00 - 16:00 with the pause and the sleep; median 282 s per query (mean
  468 s, max 55 min), 7.2 tool calls, ~96k input + 6k output tokens.

### Results

**10/60** (judge Gemma 31B; the strict automatic check gives the same 10, no
manual review needed). 45 runs without an answer: 40 called `finish` without
any `result.csv`, 2 header-only and 1 empty `result.csv`, 1 stopped by the
SDK's stuck detector, 1 timeout. Of the 15 answers, 10 right.

Why no file: 39 of the 40 ran their code as one inline `python3 -c "..."`
command. In 26 runs these scripts printed nothing: the script holds plain
double quotes (comments, f-strings), which end the shell string early, so
Python runs only the first lines and exits 0; Gemma then calls `finish`
saying the result was saved, without checking. 5 hit Python errors (mostly
`KeyError`: codebook meanings such as `'Feel safe at home?'` used as column
names), 9 printed output but never wrote the file. Tables are often stacked
with `pd.concat` instead of merged.

Same 60 queries, same judge (with the manual reviews already made):

| Model | Correct /60 | No answer / crash | by bias (having 15 / join_fanout 10 / multi_join 14 / nested_aggregation 10 / scalar_filter 11) |
|---|---|---|---|
| OpenHands + Qwen3.5-9B | 51 | 1 | 12/9/13/9/8 |
| One prompt + gpt-oss-20b | 48 | 5 | 11/8/12/10/7 |
| OpenHands + Mistral Small 4 | 47 | 1 | 12/10/10/9/6 |
| One prompt + Qwen3.5-9B, no thinking | 42 | 12 | 8/7/11/9/7 |
| One prompt + Llama-3.3-70B | 42 | 12 | 8/8/9/9/8 |
| One prompt + Mistral Small 4 | 34 | 21 | 6/4/9/8/7 |
| One prompt + Gemma 4 E2B (local) | 19 | 27 | 5/2/3/7/2 |
| **OpenHands + Gemma 4 E2B (local)** | **10** | 45 | 3/2/0/5/0 |
| One prompt + Llama-3.1-8B | 8 | 48 | 0/3/1/4/0 |

OpenHands lowers Gemma E2B (19 -> 10), unlike Qwen and Mistral, which gain
from it: right in both Gemma runs 5, only with OpenHands 5 (000015, 24, 25,
49, 66), only with one prompt 14. Every query OpenHands + Gemma gets right,
OpenHands + Qwen gets right too. Raw judge file kept outside the repository;
llama-server stopped after the run.

## Llama-3.1-8B-Instruct, LOOP_ERROR_ITUNLP (one prompt + error feedback), first 100 v3 (2026-12-12)

Label: `LOOP_ERROR_ITUNLP_LLAMA_3.1_8B_INSTRUCT`. New agent folder
`src/model/LOOP_ERROR_ITUNLP/` (runner
`evaluation/generate_and_execute_loop_error_itunlp.py`): the one-prompt
baseline's first prompt and request (it calls the baseline's `build_prompt` /
`request_code`), then, when the code raises, ITUNLP's repair prompt (failed
code + `<ExceptionType>: <message>` + earlier failures; same text as
`agents_modified_for_QA_LATTE.py`), up to 2 repairs as ITUNLP's `main.py`.
Settings as the one-prompt Llama-3.1-8B run: `--max-tokens 8192`, 5
workers, provider not pinned, temperature 0. 86 s for the 100; no provider
error.

```zsh
$PY evaluation/generate_and_execute_loop_error_itunlp.py --version 3 \
  --model meta-llama/Llama-3.1-8B-Instruct --workers 5 --max-tokens 8192 --queries ${=Q}
```

### Results

**29/100** (judge Gemma; strict check 28: the extra one is 000055, "all their
recorded information" without the computed average, judged "yes" as for the
other models; no manual review). One-prompt Llama-3.1-8B: 12/100.

| | One prompt | LOOP_ERROR_ITUNLP |
|---|---|---|
| Correct /100 | 12 | **29** |
| Code ran | 22 | 46 (21 first try, 19 after 1 repair, 6 after 2) |
| Crash (final) | 78 | 54 (after 3 tries) |
| Correct when the code ran | 12/22 | 29/46 |
| by bias (having 22 / join_fanout 18 / multi_join 21 / nested_aggregation 19 / scalar_filter 20) | 0/5/1/6/0 | 3/7/4/12/3 |

Every query right with one prompt is right here too; 17 more, 16 of them
crashes with one prompt. The 54 final crashes are almost all `KeyError`
(columns read from a table without them, e.g. `ent` without merging
ii_portad): in 32 the same error came back three times, and in 28 Llama
returned an identical script at least once (temperature 0, the repair
prompt often does not change its answer). Raw judge file kept outside the
repository.

## OpenHands LM 32B v0.1, one-prompt baseline, on a dedicated HF endpoint, first 100 v3 (2026-12-12)

Label: `BASELINE_ONE_PROMPT_OPENHANDS_LM_32B_V0.1`. `OpenHands/openhands-lm-32b-v0.1`
(commit 2487b7e, MIT, Qwen2.5-Coder-32B fine-tune, 65.5 GB BF16) is on no HF
inference provider, so it ran on a dedicated Inference Endpoint
(`evaluation/hf_endpoint/`, token HF_GPU_TOKEN, personal account):
`openhands-lm-32b-qa-latte`, 1x A100 80GB, AWS us-east-1, $2.50/h, vLLM
v0.35.0, BF16, `--max-model-len 32768`, `--gpu-memory-utilization 0.95`,
type authenticated, scale to zero after 15 min. Created 19:10, running 19:13
(3 min), 100 queries 19:14 - 19:27, paused 19:27:48: ~17.5 min of GPU,
~$0.73. Prompts 3,039 - 23,234 tokens (Qwen2.5 tokenizer, mean 12.7k), so
prompt + 8,192 always fits. Request as every one-prompt run: temperature 0,
`--max-tokens 8192`, 4 workers; ~20-50 s per query.

```zsh
HF_ENDPOINT_NAME=openhands-lm-32b-qa-latte $PY evaluation/hf_endpoint/run_baseline_on_endpoint.py \
  --version 3 --model OpenHands/openhands-lm-32b-v0.1 --max-tokens 8192 --workers 4 --queries ${=Q}
```

### Results

**73/100** (judge 71 + 2 manual reviews; strict check 65: the 8 judge-only
"yes" give state names or decoded labels instead of codes, or are 000055, as
for the other models). Manual review 000130: yes (same 3,510 households, sorted
by age as asked, only equal ages in another order; the judge said the order
was shuffled). Manual review 000132: yes (over the judge's 60k-char limit;
same 583 households, all 69 gold columns identical per household; the two
`ls` columns named ls_x / ls_y by the merge). Raw judge file kept outside the
repository.

20 crashes, all model code errors (9 `ls` merges, 10 KeyError, 1
AttributeError); 73/80 right when the code ran. By bias (of 22/18/21/19/20):
having 10, join_fanout 14, multi_join 13, nested_aggregation 19,
scalar_filter 17. Best one-prompt model after gpt-oss-20b (81) on these 100:
Llama-3.3-70B 69, Qwen3.5-9B no-think 68.

## v3 at 400 queries + test of the 3 strongest agents on the 200 new (2026-12-13)

Generation: Qwen/Qwen3.6-27B, run seed 3877985236, 236 candidates -> 200
accepted (000264 - 000499; 36 rejected: plans failing 3 times or replies
without `query_plan`), stopped at 400 by a watcher. All 400 check "yes" + gold.
Logs: processed/logs/SQL_TYPE_ALONE/v3/generation_20261213_160625.log and
plan_attempts.csv (rejected plans: issue codes per try + last error; their
JSON is not kept). 6 duplicate questions (same gold): 294=234, 369=189,
414=094, 439=179, 499=049, 404=424 (all nested_aggregation; not removed).

Test on the 200 new queries (same settings as before; judge Gemma + manual
reviews: over-limit answers checked exactly, state names / value labels
mapped to codes, tie order):

| Agent | Correct /200 (new) |
|---|---|
| OpenHands + Qwen3.5-9B | 178 |
| One prompt + gpt-oss-20b | 158 |
| OpenHands + Mistral Small 4 | 158 |

6 queries wrong for all three (292, 307, 332, 362, 415, 435), 16 for two.
Question problems found in the wrong answers (not corrected, waiting for the
user): ambiguous 271 (nested "for which ..." clause followed by "and
whose"), 292/420 ("all their recorded information" includes a table the
question never mentions), 350/435 (groups whose values are all missing kept
with an empty average, unstated), 322/415 ("For each household" never asks
for the Household ID), 443 (two different columns named "Individual ID":
ii_portad.ls and ii_ah.ls); misleading 472 (left-join note, unmatched rows
removed by a later filter); wording: repeated conditions 322/415 (+ old
031/111/201), "total total" 275, double "(ignoring missing values)" 364,
garbled group noun 438, "Which value ... has? For each, also give" 339/394,
"the Age Interviewed of households is greater than 60" 315, convoluted 429.
Causes in question_from_plan.py: a nested clause with no boundary
(`_existence`, `_Set.mod_text`); a lossless inner join plus "all their
recorded information" never name the joined table (`_join`, `_sentence`);
all-missing groups never stated (`may_be_missing`); "For each household"
without asking for the Household ID (`final.named`); conditions repeated
between "Consider ..." and "Only include those ..." (`_factor`); a
left-join note kept after a filter on the joined table; nested wording lost
after a join ("total total") or "(ignoring missing values)" written twice;
display names unique only within a table (ii_portad.ls and ii_ah.ls are both
"Individual ID"); "Which value ... has" still followed by "For each" when
n = 1. Frequent model misreadings
(question correct): scope condition of an average applied to the list (307,
312, 332, 347, 362, 453), "number of households" counted as households with
a value (316, 371, 431, 435, 444), limits ignored (Mistral 334, 339, 394, 429).

## v4: one-prompt gpt-oss-20b and Mistral Small 4 on the first 50 v4 queries (2026-12-14)

Same settings as their v3 runs: `--model openai/gpt-oss-20b --workers 5`
(HF router, unpinned); `--model mistral-small-2603 --thinking off
--max-tokens 8192 --workers 1` with `HF_MAX_RETRIES=10` (0 rate-limit
failures). Judge Gemma + manual reviews (raw judge CSVs kept outside
the repository): gpt-oss-20b 000054 yes (tie order only, 4 states at 1
household); Mistral 000041 and 000056 yes (state names instead of `ent`
codes, values identical).

| Agent | v4 /50 | v3, per block of 50 | Crashes (of which `ls`) |
|---|---|---|---|
| One prompt + gpt-oss-20b | 29 | 36-46 | 7 (5) |
| One prompt + Mistral Small 4 | 20 | 25-30 | 25 (18) |

By bias (gpt-oss / Mistral): count_column 4/1 of 10, having 7/6 of 10,
join_fanout 7/6 of 10, multi_join 6/2 of 12, scalar_filter 5/5 of 8.
16 queries wrong for both, 15 right for both.
Main cause: COUNT(column) on a yes/no-type column (codebook question with
labels or a "?" meaning: ah04d1_1 "Value motor car?", in01h_1, su021, ah03n,
inr02a ...). The question says "the number of these households with a
recorded "HHM owns other assets?"" (= answered the question, 9,039 of 9,092
in ii_ah); the models count "Yes" or the sibling amount column (in01h_2,
su022). 9 queries have such a count: 3/9 for each model; 8 with a count of
an amount column only: gpt-oss 6/8, Mistral 3/8; 33 without COUNT(column):
gpt-oss 20/33, Mistral 14/33. Sibling-column confusion also outside counts:
"Value poultry?" (ah04m_1, codes 1/8) vs "Value poultry" (ah04m_2) in 047, 063.
Question problems (not corrected, waiting for the user): 000011 asks the same
count twice ("that number, and the number of these households": the second is
COUNT of a column the filters make always recorded); 000058 garbled ("List
the result with more than 0.1 of these households with a recorded ...":
whole-table count followed by a HAVING); 000044 trivial HAVING ("fewer than
1000000"); codebook label "Value" gives "whose "Total debts + interests" is
"Value"" (044, 059, 064, 011).

These two runs used the tables with `ls`. From 2026-12-14 v4 reads the tables
without `ls` (`raw_data/hh09dta_b2/no_ls/`, see the v4 README).

## v4 rebuilt from zero (2026-12-14): 50 new queries, one-prompt Qwen3.5-9B no-think and Mistral Small 4

The first 50 v4 queries and their two evaluations were moved to
`archive/v4_first_set_2026-12-14/` (same layout). New set generated with the
repaired v4 (tables without `ls`, four biases, column statistics in the
prompt, "with an answer recorded to" for counts of coded columns): 62
candidates, 50 accepted (81%; first set 68%), 20 min; having 15, multi_join
12, scalar_filter 12, count_column 11; all 50 check "yes" + gold. Filters that
remove nothing: 7 of 95, all HAVING on counts (`n_households >= 1`), none on
rows and no absurd threshold (first set: 8 of 94, incl. `< 1000000` and 2 row
filters keeping every code).

Runs (same settings as v3): Qwen `--model Qwen/Qwen3.5-9B --thinking off
--hf-provider parasail --workers 8`; Mistral `--model mistral-small-2603
--thinking off --max-tokens 8192 --workers 1`, `HF_MAX_RETRIES=10`. Judge
Gemma; manual review: Qwen 000052 no (empty prediction, no columns, the judge
could not read it). Raw judge CSVs kept outside the repository.

| Agent | v4 /50 | v3 per 50 | Crashes (`ls`) |
|---|---|---|---|
| One prompt + Qwen3.5-9B no-think | 24 | 32-35 | 20 (0) |
| One prompt + Mistral Small 4 | 27 | 25-30 (first v4 set: 20) | 13 (0) |

By bias (Qwen / Mistral): having 6/9 of 15, multi_join 8/7 of 12,
scalar_filter 6/6 of 12, count_column 4/5 of 11. Both right 17, both wrong 16.
Qwen crashes: 15 KeyError (columns read from a table not merged), 2 `&`
precedence, 3 other. "with an answer recorded to" (3 questions): read as
"answered" in 3 of 4 code attempts (Mistral 000033 still filters "Value");
the 6 answers are 1 right, 4 crashes for other reasons.
Data problem found (not fixed, waiting for the user): 6 coded columns whose
recorded values have no codebook label: se05_1h-se05_1l (labels shifted by one
column: "Saved" se05_1i holds 9 = "You did not take any measure"'s code) and
vlh05 (labels Yes 1 / No 2 / NA 9, data 1 and 3). Used by 000025, 035, 037,
043 (043: "whose "Saved" is 9", both models wrong). Question problem: 000013
keeps a state whose average is empty (all missing) without saying so (known
`may_be_missing` issue).
