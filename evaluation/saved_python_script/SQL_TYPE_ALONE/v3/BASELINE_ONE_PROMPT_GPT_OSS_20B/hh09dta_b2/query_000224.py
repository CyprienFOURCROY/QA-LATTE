import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_vlh = tables["ii_vlh"]
    df_portad = tables["ii_portad"]
    # Filter households with at least one robbery
    df_filtered = df_vlh[df_vlh["vlh13"] > 0]
    # Merge with state information
    df_merged = df_filtered.merge(df_portad[["folio", "ent"]], on="folio", how="inner")
    # Compute average number of robberies per state
    df_grouped = df_merged.groupby("ent", as_index=False)["vlh13"].mean()
    # Get top 3 states by average
    df_top3 = df_grouped.sort_values("vlh13", ascending=False).head(3)
    # Rename column for clarity
    df_top3 = df_top3.rename(columns={"vlh13": "average_vlh13"})
    return df_top3