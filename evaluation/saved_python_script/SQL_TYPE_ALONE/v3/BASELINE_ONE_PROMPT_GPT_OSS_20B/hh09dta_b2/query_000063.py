import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_vlh = tables["ii_vlh"]
    
    # Filter households in Jalisco (ent == 14) and age > 30
    mask = (df_portad["ent"] == 14) & (df_portad["edad"] > 30)
    df_filtered = df_portad.loc[mask, ["folio", "edad"]].copy()
    
    # Merge with vlh to get total times robbed since 2005
    df_filtered = df_filtered.merge(df_vlh[["folio", "vlh18a"]], on="folio", how="left")
    
    # Compute average vlh18a over the filtered set, ignoring NaNs
    avg_vlh18a = df_filtered["vlh18a"].mean(skipna=True)
    
    # Keep households with vlh18a > average
    df_filtered = df_filtered[df_filtered["vlh18a"] > avg_vlh18a]
    
    # Merge with in to get amount received directly Other Government Program (in02a10)
    df_filtered = df_filtered.merge(df_in[["folio", "in02a10"]], on="folio", how="left")
    
    # Compute averages, ignoring NaNs
    avg_age = df_filtered["edad"].mean(skipna=True)
    avg_amount = df_filtered["in02a10"].mean(skipna=True)
    
    return pd.DataFrame(
        {"average_age": [avg_age], "average_amount_other_gov_program": [avg_amount]}
    )