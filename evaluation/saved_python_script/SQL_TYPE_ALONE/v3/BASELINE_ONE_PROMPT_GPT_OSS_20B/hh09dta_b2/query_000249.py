import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_vlh = tables["ii_vlh"]
    df_portad = tables["ii_portad"]
    
    # Filter households where "Feel safe at home?" is Very safe (1) or Safe (2)
    safe_mask = df_vlh["vlh04"].isin([1, 2])
    df_safe = df_vlh.loc[safe_mask].copy()
    
    # Replace missing values in vlh18a with 0
    df_safe["vlh18a"] = df_safe["vlh18a"].fillna(0)
    
    # Merge with portad to get state (ent)
    df_merged = df_safe.merge(df_portad[["folio", "ent"]], on="folio", how="left")
    
    # Compute average per state
    result = (
        df_merged.groupby("ent")["vlh18a"]
        .mean()
        .reset_index()
        .rename(columns={"vlh18a": "average_vlh18a"})
        .sort_values("average_vlh18a", ascending=False)
        .head(5)
    )
    
    return result