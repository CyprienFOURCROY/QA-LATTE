import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]
    
    # Merge relevant columns
    df = (
        df_portad.merge(df_crh[["folio", "crh04_1", "crh04_2"]], on="folio", how="inner")
        .merge(df_vlh[["folio", "vlh18a"]], on="folio", how="inner")
    )
    
    # Apply filters
    df_filtered = df[
        (df["crh04_1"] == 1) &
        (df["edad"] > 35) &
        (df["crh04_2"].fillna(0) > 50000)
    ].copy()
    
    # Replace missing values in vlh18a with 0
    df_filtered["vlh18a"] = df_filtered["vlh18a"].fillna(0)
    
    # Compute average per state
    result = (
        df_filtered.groupby("ent")["vlh18a"]
        .mean()
        .reset_index()
        .rename(columns={"ent": "State", "vlh18a": "average_total_times_entered_rob_since_2005"})
        .sort_values("average_total_times_entered_rob_since_2005", ascending=False)
        .head(5)
    )
    
    return result