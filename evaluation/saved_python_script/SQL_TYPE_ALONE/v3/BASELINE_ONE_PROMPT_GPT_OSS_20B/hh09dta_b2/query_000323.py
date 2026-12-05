import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_vlh = tables["ii_vlh"]
    
    # Filter households with Individual ID "01"
    df_filtered = df_portad[df_portad["ls"] == "01"]
    
    # Join with nna to get non-ag business ownership
    df_joined = df_filtered.merge(df_nna[["folio", "nna01"]], on="folio", how="inner")
    df_joined = df_joined[df_joined["nna01"] == 1]
    
    # Join with vlh to get number of times robbed in HH since 2005
    df_joined = df_joined.merge(df_vlh[["folio", "vlh13a"]], on="folio", how="inner")
    df_joined = df_joined[df_joined["vlh13a"] > 0]
    
    # Compute average age per state
    result = (
        df_joined
        .groupby("ent", as_index=False)["edad"]
        .mean()
        .rename(columns={"ent": "State", "edad": "average_age"})
        .sort_values("average_age", ascending=False)
        .head(5)
        .reset_index(drop=True)
    )
    
    return result