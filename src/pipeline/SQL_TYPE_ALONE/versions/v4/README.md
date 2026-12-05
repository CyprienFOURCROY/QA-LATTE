# v4 (active)

Same pipeline as v3 (model Qwen/Qwen3.6-27B, same tables, same checks), with
two changes against the weaknesses of v3:

1. **count_column bias** replaces nested_aggregation. The plan must contain a
   "count" over a column with missing values among the counted rows, so that
   COUNT(column) differs from COUNT(*) (the number of rows) in at least one group.
   Prompt block: `_count_column_bias_block` (prompt.py). Checked after
   execution by `checks.count_differs_from_rows` (issue `count_equals_rows`,
   sent back to the LLM for repair).
2. **Required columns.** For every extra table shown to the LLM (none for
   ii_portad, which is in every query and only has State, Age and an
   administrative code), one column is drawn
   at random among the columns it sees that have at least 500 recorded values
   (`MIN_RECORDED_VALUES`; keys folio/ls excluded), from the query's seed
   (`generation.draw_required_columns`). 136 of the 278 named columns qualify;
   nearly empty columns gave empty answers (smoke test: 2 of 5 accepted). The prompt says "use as
   many columns as you want, but the plan must use each of these columns at
   least once" (`required_columns_block`). Checked by the Pydantic schema
   (validation context, `QueryPlan.check_required_columns`, any reference
   counts; issue `schema:required_column_unused`, sent to repair).

The dataset CSV and `plan_attempts.csv` have an extra column
`required_columns` (JSON list of "table.column").

3. **Columns without a codebook meaning are hidden** from the LLM
   (`nameable_columns`): 18 columns of ii_ah (ah05a, ah05n, ...) that a
   question could only name by their code.
4. **Tables without `ls`** (2026-12-14). v4 reads `raw_data/hh09dta_b2/no_ls/`
   (`src/pipeline/data_paths.py`): ii_portad, ii_ah and ii_inr rewritten without
   `ls` (Individual ID of the respondent: one row per household and the same
   value in the three tables, so `folio` alone joins them), their codebook
   entries for `ls` removed, every other file a symlink to the original.
   Agents kept merging on ["folio", "ls"] and crashed (text '02' in ii_portad
   vs float 2.0 elsewhere, or `ls` missing from the other table). Generation,
   check, gold, regenerate, the agent harness, the OpenHands workspace and the
   viewer all pick the folder from the version; v2/v3 keep the original data.
   Build (and check against the originals) with `build_data.py`. No v4 plan
   used `ls`: the 50 gold answers and questions are unchanged; 19 stored
   scripts were recompiled (their join no longer renames `ls`).
5. **Count wording for coded columns** (2026-12-14). A count of a column with
   coded answers (codebook value labels, or a "...?" name whose recorded values
   are one-digit codes, like ah04d1_1 "Value motor car?" = 1/8) is phrased
   "the number of these households with an answer recorded to "X?"" (answered,
   whatever the answer); amounts keep "with a recorded "X"". On v4 only:
   `QUESTION_OPTIONS = {"answer_counts": True}` in generation.py, passed to
   `verbalize_plan` at generation and by `SQL_TYPE_Regenerate_Questions.py`
   (`--dry-run` to preview). 6 of the first 50 questions changed (000009, 034,
   035, 044, 058, 064); v3 regenerates unchanged.
6. **Four biases** (2026-12-14): having, scalar_filter, multi_join,
   count_column. join_fanout is dropped (no join can multiply rows on these
   tables). Queries 000001-000073 were made with the 5-bias rotation.
7. **Column statistics in the generation prompt** (2026-12-14,
   `prompt.column_statistics`): per column, recorded and missing values;
   coded columns: count per code; other numbers: min, max, mean, median;
   computed on the full tables, with a line asking for thresholds that keep
   some rows and remove others. About 2,000 tokens for 3 tables.
