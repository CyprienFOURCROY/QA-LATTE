import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_se = tables["ii_se"]
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    
    # Filter households with disease/accident/hospital in last 5 years
    df_filtered = df_se[df_se["se01b"] == 1]
    
    # Merge with household info to get state
    df_merged = df_filtered.merge(df_portad[["folio", "ent"]], on="folio", how="inner")
    
    # Merge with income data to get amount received directly Other Government Program
    df_merged = df_merged.merge(df_in[["folio", "in02a10"]], on="folio", how="inner")
    
    # Compute average per state, ignoring NaN
    result = (
        df_merged
        .groupby("ent")["in02a10"]
        .mean()
        .reset_index()
        .rename(columns={"in02a10": "average_amount"})
    )
    
    # Keep only states with average > 1000
    result = result[result["average_amount"] > 1000]
    
    return result