import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_inr = tables["ii_inr"]
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    
    # Filter households that produce/sell dairy food (Yes)
    df_filtered = df_inr[df_inr["inr02a"] == 1]
    
    # Merge with household info and income data
    df_merged = df_filtered.merge(df_portad[["folio", "ent"]], on="folio", how="inner") \
                           .merge(df_in[["folio", "in02a10"]], on="folio", how="inner")
    
    # Treat missing values as 0
    df_merged["in02a10"] = df_merged["in02a10"].fillna(0)
    
    # Compute average per state
    avg_by_state = (
        df_merged.groupby("ent")["in02a10"]
        .mean()
        .reset_index()
        .rename(columns={"in02a10": "average_in02a10"})
        .sort_values("average_in02a10", ascending=False)
        .head(2)
    )
    
    return avg_by_state