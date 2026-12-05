import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    # Merge on household ID
    df = df_vlh.merge(df_portad, on="folio", how="inner")
    # Filter households where "Feel safe at home?" is "Unsafe" (value 3)
    df_unsafe = df[df["vlh04"] == 3]
    # Count households per state
    counts = (
        df_unsafe.groupby("ent")
        .size()
        .reset_index(name="count")
    )
    # Keep only states with more than 5 households
    counts = counts[counts["count"] > 5]
    # Sort descending by count
    counts = counts.sort_values("count", ascending=False).reset_index(drop=True)
    return counts