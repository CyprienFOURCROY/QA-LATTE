import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_se = tables["ii_se"]
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    
    # Filter households where last 5 years HH: lost viv/neg natural disaster is Yes (se01d == 1)
    df_filtered = df_se[df_se["se01d"] == 1]
    
    # Merge with portad to get state (ent)
    df_merged = df_filtered.merge(df_portad[["folio", "ent"]], on="folio", how="inner")
    
    # Merge with crh to get debt value (crh04_2)
    df_merged = df_merged.merge(df_crh[["folio", "crh04_2"]], on="folio", how="inner")
    
    # Compute average debt per state, ignoring NaNs
    result = (
        df_merged
        .groupby("ent")["crh04_2"]
        .mean()
        .dropna()
        .reset_index()
        .rename(columns={"crh04_2": "average_crh04_2"})
        .sort_values("average_crh04_2", ascending=False)
        .head(10)
    )
    
    return result