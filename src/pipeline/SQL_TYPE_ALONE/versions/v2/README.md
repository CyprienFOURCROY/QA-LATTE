# v2 (closed)

- Generation model: gpt-5 (OpenAI). gpt-5 is now deprecated on the OpenAI API
  (404 model_not_found), so v2 can no longer be extended.
- Biases: having, scalar_filter, multi_join, nested_aggregation, join_fanout.
- Data: `processed/dataset_query_v2.csv` (2026-11-26).
- This folder holds today's prompt/generation code with v2's model: the code
  that generated the v2 queries was not kept separately (the repository has a
  single commit), and the pipeline gained checks since then (seeds, tie hints,
  repair prompt). Prompts and biases are the same as v3's.
