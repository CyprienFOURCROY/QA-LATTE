import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_vlh = tables["ii_vlh"]
    df_portad = tables["ii_portad"]
    # Filter households where "Feel safe at home?" is Unsafe or Very unsafe
    unsafe = df_vlh[df_vlh["vlh04"].isin([3, 4])]
    # Merge with portad to get state
    merged = unsafe.merge(df_portad[["folio", "ent"]], on="folio", how="inner")
    # Count per state
    counts = merged.groupby("ent").size().reset_index(name="count")
    # Keep states with at least 5 households
    counts = counts[counts["count"] >= 5]
    # Sort by count descending and take top 5
    result = counts.sort_values("count", ascending=False).head(5).reset_index(drop=True)
    return result