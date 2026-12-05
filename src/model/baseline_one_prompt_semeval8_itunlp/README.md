# baseline_one_prompt_semeval8_itunlp

One-prompt baseline derived from the SemEval-8 ITUNLP agent
(`src/model/semeval8-itunlp/`).

The model gets one prompt per question and writes pandas code once. The code
is run once, and a crash is final: the model never sees the error.

It is the first attempt of the QA-LATTE version of the agent
(`semeval8-itunlp/utilities/agents_modified_for_QA_LATTE.py`, called with
`error_code=None`): same prompt, model routing and request settings. That
is checked by `tests/test_semeval_harness.py`
(`BaselineIsTheAgentsFirstPromptTest`). The difference is that the full
agent then repairs failed code (`--max-retries`, default 2, as in its own
`main.py`).

| | Baseline one prompt | SemEval-8 ITUNLP |
|---|---|---|
| Runner | `evaluation/generate_and_execute_baseline_one_prompt.py` | `evaluation/generate_and_execute_semeval.py` |
| Agent code | `one_prompt_agent.py` (this folder) | `semeval8-itunlp/utilities/agents_modified_for_QA_LATTE.py` |
| Calls per question | 1 | 1, plus up to 2 repairs when the code fails to run |
| Label | `BASELINE_ONE_PROMPT_<MODEL>` | `SEMEVAL8_<MODEL>` |

Every SemEval run made before 2026-12-11 used this one-prompt setting; those
results are stored under the `BASELINE_ONE_PROMPT_*` labels.

```bash
python3 evaluation/generate_and_execute_baseline_one_prompt.py --version 3 --model Qwen/Qwen3.5-9B
```

Since 2026-12-11 the prompt (here and in the SemEval-8 agent) also says "The
code runs with pandas 2.3.3 and numpy 2.3.3." (the versions in
`requirements.txt`, also stated to Spider-Agent). Runs made before that date
had the prompt without this sentence.
