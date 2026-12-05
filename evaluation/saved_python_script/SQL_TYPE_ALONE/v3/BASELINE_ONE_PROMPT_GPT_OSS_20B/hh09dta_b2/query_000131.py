import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]
    # Filter households with electronic device value > 0 and marked as Yes
    df_filtered = df_ah[(df_ah["ah04e_1"] == 1) & (df_ah["ah04e_2"] > 0)]
    # Merge with portad to get state
    df_merged = df_filtered.merge(df_portad[["folio", "ent"]], on="folio", how="inner")
    # Group by state
    grouped = df_merged.groupby("ent").agg(
        average_value=("ah04e_2", "mean"),
        count=("ah04e_2", "count")
    ).reset_index()
    # Filter groups with at least 3 households and average > 1000
    filtered_groups = grouped[(grouped["count"] >= 3) & (grouped["average_value"] > 1000)]
    # Get top 10 states by average_value descending
    result = filtered_groups.sort_values("average_value", ascending=False).head(10)
    return result[["ent", "average_value", "count"]]