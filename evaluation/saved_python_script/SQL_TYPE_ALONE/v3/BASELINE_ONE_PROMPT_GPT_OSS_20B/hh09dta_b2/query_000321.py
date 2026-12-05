import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_vlh = tables["ii_vlh"]
    df_portad = tables["ii_portad"]
    # Filter households that entered force robbery into current dwelling
    df_filtered = df_vlh[df_vlh["vlh12a"] == 1]
    # Merge with portad to get state information
    df_merged = df_filtered.merge(df_portad[["folio", "ent"]], on="folio", how="inner")
    # Count households per state
    df_counts = (
        df_merged.groupby("ent")
        .size()
        .reset_index(name="count")
    )
    # Keep states with more than 5 households and get top 10 by count
    result = (
        df_counts[df_counts["count"] > 5]
        .sort_values("count", ascending=False)
        .head(10)
        .reset_index(drop=True)
    )
    return result