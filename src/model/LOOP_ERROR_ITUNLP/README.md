# LOOP_ERROR_ITUNLP

The one-prompt ITUNLP baseline (`src/model/baseline_one_prompt_semeval8_itunlp/`)
plus the error-feedback loop of the SemEval-8 ITUNLP agent
(`src/model/semeval8-itunlp/`, `main.py` / `utilities/agents.py`).

1. First attempt: the baseline's prompt and request, unchanged (it calls the
   baseline's `build_prompt` and `request_code`).
2. The code is run. If it raises, the model gets a repair prompt: the same
   context (dataset, schema, question, instructions), the failed code and the
   error as `<ExceptionType>: <message>`, then the earlier failed attempts.
3. Up to `--max-retries` repairs (default 2, as `run_pipeline(...,
   max_retries=2)` in ITUNLP's `main.py`): at most 3 tries per question.

Only execution errors are sent back. An answer that runs but is wrong is
final, and an empty model reply is not repaired (as upstream).

| | Baseline one prompt | LOOP_ERROR_ITUNLP |
|---|---|---|
| Runner | `evaluation/generate_and_execute_baseline_one_prompt.py` | `evaluation/generate_and_execute_loop_error_itunlp.py` |
| Agent code | `baseline_one_prompt_semeval8_itunlp/one_prompt_agent.py` | `loop_error_agent.py` (this folder) |
| Calls per question | 1 | 1, plus up to 2 repairs when the code fails to run |
| Label | `BASELINE_ONE_PROMPT_<MODEL>` | `LOOP_ERROR_ITUNLP_<MODEL>` (`_RETRIES<N>` if not 2) |

Outputs: `<query>.py` is the last code; each failed attempt is also kept as
`<query>_attempt<N>.py` next to it. The repair prompt is the QA-LATTE
version of ITUNLP's, the same text as
`semeval8-itunlp/utilities/agents_modified_for_QA_LATTE.py` (checked by
`tests/test_loop_error_itunlp.py`, with the first attempt = baseline).

```bash
python3 evaluation/generate_and_execute_loop_error_itunlp.py --version 3 \
    --model meta-llama/Llama-3.1-8B-Instruct --max-tokens 8192 --workers 5
```
