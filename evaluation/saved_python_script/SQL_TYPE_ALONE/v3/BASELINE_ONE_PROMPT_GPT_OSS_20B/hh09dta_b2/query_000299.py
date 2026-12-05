import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_vlh = tables["ii_vlh"]
    df_portad = tables["ii_portad"]
    # Merge on household ID
    df = df_vlh.merge(df_portad, on="folio", how="inner")
    # Filter households where 'Entered force rob in HH' is 'No' (vlh12c == 3)
    df_filtered = df[df["vlh12c"] == 3]
    # Count distinct households per state
    counts = (
        df_filtered.groupby("ent")["folio"]
        .nunique()
        .reset_index(name="max_households")
    )
    # Get top 5 states by count
    result = counts.sort_values("max_households", ascending=False).head(5).reset_index(drop=True)
    return result