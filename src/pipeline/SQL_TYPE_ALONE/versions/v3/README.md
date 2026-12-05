# v3 (closed)

- Generation model: Qwen/Qwen3.6-27B through the Hugging Face router.
- Biases: having, scalar_filter, multi_join, nested_aggregation, join_fanout
  (same prompts as v2).
- Data: `processed/dataset_query_v3.csv`, 400 queries (2026-12-01 to 2026-12-13).
- Known weaknesses that motivated v4: the generation tables are all one row
  per household, so nested_aggregation is degenerate (6 duplicate questions);
  Qwen ignores most of the tables it is offered and reuses the same columns
  (State in 310 of 400 queries, Age in 224).
