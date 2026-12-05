import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_se = tables["ii_se"]
    df_portad = tables["ii_portad"]
    # Filter households that borrowed
    borrowed = df_se[df_se["se05_1a"] == 1]
    # Merge with portad to get state
    merged = borrowed.merge(df_portad[["folio", "ent"]], on="folio", how="inner")
    # Count households per state
    counts = merged.groupby("ent").size().reset_index(name="count")
    # Keep states with at least 50 households
    counts = counts[counts["count"] >= 50]
    # Get top 5 states by count
    top5 = counts.sort_values("count", ascending=False).head(5).reset_index(drop=True)
    return top5[['ent', 'count']]