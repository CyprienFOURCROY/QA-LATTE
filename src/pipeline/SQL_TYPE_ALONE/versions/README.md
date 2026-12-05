# Benchmark versions

Each version has its own prompt and generation code in `vN/`:

| | `prompt.py` | `generation.py` | `README.md` |
|---|---|---|---|
| what | the plan-generation prompt (bias blocks, examples, wording) | table draw, prompt building, checks, saving, CLI (`cli()`) | what the version is and what changed |

Run a version through the common entry point:

```bash
python3 src/pipeline/SQL_TYPE_ALONE/SQL_TYPE_Generation.py --version 4 --n-queries 5
python3 src/pipeline/SQL_TYPE_ALONE/SQL_TYPE_Generation.py --version 4 --help
```

Outputs stay as before, per version: `processed/dataset_query_vN.csv`,
`processed/python_script_for_queries/SQL_TYPE_ALONE/vN/`,
`processed/gold_answer/SQL_TYPE_ALONE/vN/`, `processed/logs/SQL_TYPE_ALONE/vN/`.
The check and gold stages (`SQL_TYPE_Check_Code.py`, `SQL_TYPE_creating_gold_answer.py`)
take `--version N` and only change folders.

Shared by every version (not copied): the plan schema (`query_plan_schema.py`),
the static and post-execution checks (`plan_semantics.py`, `plan_execution.py`),
the compiler (`json_to_pandas.py`), the question generator (`question_from_plan.py`),
the repair loop (`repair_query_json.py`) and the LLM client (`llm_backend.py`),
in `src/model/QA_LATTE/QueryGeneration/SQL_TYPE_ALONE/`. A change there applies to
every version (stored questions can be re-phrased with `SQL_TYPE_Regenerate_Questions.py`).

| Version | Status | Generation model | Biases (rotation by script index) | Prompt additions |
|---|---|---|---|---|
| v1 | deleted 2026-11-25 | - | none | - |
| v2 | closed | gpt-5 (now deprecated on the OpenAI API) | having, scalar_filter, multi_join, nested_aggregation, join_fanout | - |
| v3 | closed (400 queries) | Qwen/Qwen3.6-27B | same as v2 | - |
| v4 | active | Qwen/Qwen3.6-27B | having, scalar_filter, multi_join, **count_column** (join_fanout dropped 2026-12-14) | **one imposed column per table shown**; tables without `ls`; **column statistics**; coded counts worded "with an answer recorded to" |

To start a new version: copy the last `vN/` folder to `vN+1/`, set `VERSION`
(and the model) at the top of `generation.py`, change what the version changes,
and describe it in its `README.md` and in the table above.
