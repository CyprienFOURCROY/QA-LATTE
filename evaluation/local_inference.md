# Local inference: Gemma 4 E2B with the one-prompt baseline

How the Gemma 4 E2B run of the v3 benchmark was made (2026-12-09), so that
it can be repeated. The agent is the one-prompt baseline derived from the
SemEval-8 ITUNLP agent (`src/model/baseline_one_prompt_semeval8_itunlp/`:
one prompt, no repair), as for every other model evaluated before
2026-12-11; its prompt and the evaluation code are the same as for those
models, only the endpoint the agent talks to is different.

## Why local

`google/gemma-4-E2B-it` is not served by any Hugging Face inference provider:
the router's model list (`GET https://router.huggingface.co/v1/models`) has
no E2B model, and the Hub API gives an empty `inferenceProviderMapping` for
it. All other open models of the benchmark (gpt-oss, Qwen3.5-9B,
Llama-3.1-8B, the Gemma 4 31B judge) run through the router. E2B is
therefore run on the local machine with llama.cpp, whose server speaks the
same OpenAI chat-completions protocol.

## Setup

| | |
|---|---|
| Machine | Apple M4, 24 GB unified memory (MacBook Air), macOS 15 (Darwin 24.5) |
| Inference engine | llama.cpp `llama-server` 0.7.0 (build 11669, commit `620d2225c`), Homebrew, Metal |
| Model | `ggml-org/gemma-4-E2B-it-GGUF`, file `gemma-4-E2B-it-Q8_0.gguf` (4,967,491,520 bytes) |
| Hub revision | `2a8538c2e2d4687953a86c422c7c623cfd022880` |
| SHA-256 | `c36d5e6be0d91124d8b995f5ad4e1ab0d307f6d95cdd08308820350dbd96ad15` |
| Quantisation | Q8_0 (8-bit) of the official `google/gemma-4-E2B-it` weights. Close to, but not bit-identical with, the BF16 model (BF16 file: 9.3 GB). Chosen for speed. |
| Vision projector | not loaded (`--no-mmproj`): the benchmark is text only |

The file is downloaded by `llama-server -hf` into the Hugging Face cache
(`~/.cache/huggingface/hub/models--ggml-org--gemma-4-E2B-it-GGUF/`).

## Server

```bash
llama-server -hf ggml-org/gemma-4-E2B-it-GGUF:Q8_0 \
  -c 131072 -np 2 -ngl 99 \
  --host 127.0.0.1 --port 8089 --no-mmproj
```

- `-c 131072 -np 2`: 2 parallel slots of 65,536 tokens each (prompt + thinking + answer).
- `-ngl 99`: every layer on the GPU (Metal).
- Every other option is llama.cpp's default. In particular `--reasoning auto`,
  see "Thinking" below.

Check: `curl -s http://127.0.0.1:8089/v1/models`.

## Thinking

**This run has thinking ON. That is not the model's official default.**

- Google's chat template (`google/gemma-4-E2B-it`, `chat_template.jinja`)
  sets `enable_thinking | default(false)`: without an explicit request, the
  model answers without thinking.
- llama-server's default `--reasoning auto` turns thinking on whenever the
  template supports it, so every request of this run was made with thinking.
- The server returns the thinking in `reasoning_content` and the answer in
  `content`. The agent reads only `content` (as for the Hugging Face
  reasoning models), so its code comes from the answer only.

Hence the run is the thinking-on run, comparable with
`BASELINE_ONE_PROMPT_QWEN3.5_9B` (Qwen, thinking on; archived 2026-12-12,
files in `archive/`). Its output folders are
labelled `BASELINE_ONE_PROMPT_GEMMA_4_E2B_IT` (the runner was given no
`--thinking` flag).

To run the official default (thinking off), start the server with
`--reasoning off` (or `--chat-template-kwargs '{"enable_thinking": false}'`).
Not run yet. To keep both runs apart, use a different label for it, e.g. move
the outputs to `BASELINE_ONE_PROMPT_GEMMA_4_E2B_IT_NOTHINK`. The runner's `--thinking
off` sends `reasoning_effort: none`, which is meant for Hugging Face
providers; it has not been tested against llama-server.

## Agent run

Script: `evaluation/generate_and_execute_baseline_one_prompt.py` (the run
itself was made on 2026-12-09 with `generate_and_execute_semeval.py`, which
was then the one-prompt runner; same request). The only difference from a
Hugging Face run is two environment variables, set for this process only:

```zsh
# zsh (macOS default shell); in bash write $Q instead of ${=Q}
PY=/Library/Frameworks/Python.framework/Versions/3.13/bin/python3   # project Python, not .venv-spider-agent
Q=$($PY -c "import pandas as pd; d=pd.read_csv('processed/dataset_query_v3.csv').head(100); print(' '.join(d.python_script_path.str.extract(r'(query_\d+)')[0]))")

HF_BASE_URL=http://127.0.0.1:8089/v1 HF_TOKEN=local \
  $PY evaluation/generate_and_execute_baseline_one_prompt.py --version 3 \
    --model google/gemma-4-E2B-it --max-tokens 32768 --workers 2 --queries ${=Q}
```

- `HF_BASE_URL`: the agent sends every model with a `/` in its id (not
  `gpt-*`) to `HF_BASE_URL` (`provider_for` in `one_prompt_agent.py`);
  pointing it at the local server is enough. The `.env` values do not
  override these (`load_dotenv` keeps variables already set).
- `HF_TOKEN=local`: llama-server checks no key; a placeholder keeps the real
  Hugging Face token from being sent to the local server.
- `--queries`: the first 100 rows of `processed/dataset_query_v3.csv`
  (query_000001 to query_000135), the same 100 queries as every other v3
  model. v3 now has 200 queries; without `--queries` all 200 would run.
- `--max-tokens 32768`: cap on thinking + answer. Prompts are at most ~19.5k
  tokens (Gemma tokenizer), so prompt + cap stays below the 65,536-token slot.
- `--workers 2`: one query per server slot.
- Request settings are the agent's own: `temperature=0`, one call per query,
  no tools. llama.cpp's other sampling defaults apply but do not matter at
  temperature 0. Two requests are processed together, so results are not
  guaranteed to be bit-for-bit repeatable.

Outputs (as for every agent run):

- code: `evaluation/saved_python_script/SQL_TYPE_ALONE/v3/BASELINE_ONE_PROMPT_GEMMA_4_E2B_IT/hh09dta_b2/`
- answers: `evaluation/predicted_answers/SQL_TYPE_ALONE/v3/BASELINE_ONE_PROMPT_GEMMA_4_E2B_IT/hh09dta_b2/`

## Judge

Unchanged: `google/gemma-4-31B-it` through the Hugging Face router (real
`HF_TOKEN`, normal environment):

```bash
$PY evaluation/compare_answers.py --version 3 --question-type SQL_TYPE_ALONE \
  --model-name BASELINE_ONE_PROMPT_GEMMA_4_E2B_IT --dataset hh09dta_b2
```

Result: `evaluation/results/SQL_TYPE_ALONE_BASELINE_ONE_PROMPT_GEMMA_4_E2B_IT_hh09dta_b2_v3_eval.csv`.

## Measured (100 requests)

| | |
|---|---|
| Prompt | 481 - 23,739 tokens (Gemma tokenizer) |
| Thinking + answer | mean 1,269, max 2,998 tokens (cap 32,768 never reached) |
| Context | `truncated = 0` on every request; largest request well under the 65,536-token slot |
| Prompt reading | ~365 - 570 tokens/s |
| Generation | ~9 - 28 tokens/s per slot (2 slots in parallel) |
| Time | 134 s per query on average (max 277 s), 2 in parallel: 1h52 for the 100 (2026-12-09, 16:37 - 18:29) |
| Judge | ~1.5 min (42 crashes need no judge call) |

No API cost for the agent: everything runs on the local machine (the judge
uses the Hugging Face router as for every model).

## Results

Judge Gemma 4 31B, first 100 v3 queries: **38/100** (judge 37, plus 000130
by manual review: the answer is identical to the gold, 3,510 rows, but the
judge said it had extra rows; the same manual review was made for the other
models). Raw judge file kept outside the repository.

Same 100 queries, same one-prompt agent and judge:

| Model | Correct /100 |
|---|---|
| gpt-oss-20b | 81 |
| gpt-oss-120b (archived 2026-12-12) | 79 |
| Qwen3.5-9B, thinking on (archived 2026-12-12) | 78 |
| Qwen3.5-9B, thinking off | 68 |
| **Gemma 4 E2B, thinking on (local Q8_0)** | **38** |
| Llama-3.1-8B-Instruct | 12 |

By bias (Gemma 4 E2B / Llama-3.1-8B / Qwen3.5-9B think): having 8/0/14 of
22, join_fanout 5/5/17 of 18, multi_join 6/1/14 of 21, nested_aggregation
13/6/18 of 19, scalar_filter 6/0/15 of 20.

Outcomes: 42 scripts crash, 20 run but give a wrong answer, 38 correct.
Crashes: 27 `KeyError: 'ii_xxx_enriched'` (the model takes the name of a
codebook file, `ii_crh_enriched.txt`, as a table name), 7 merges on `ls`
(object vs float, the usual crash of the larger models too), 7 other missing
columns, 1 other ValueError. Judge vs strict automatic check (same rows,
every gold column found): agree on 97 of 100; 000130 above, and 000055,
000080 judged "yes" although a gold column is missing (000080: the two
constant group keys).

## Clean-up

Stop the server (Ctrl-C in its terminal). The model file stays in the
Hugging Face cache (5 GB) until it is deleted:
`rm -r ~/.cache/huggingface/hub/models--ggml-org--gemma-4-E2B-it-GGUF`.
