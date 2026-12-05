import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_nna = tables["ii_nna"]
    df_vlh = tables["ii_vlh"]
    df_portad = tables["ii_portad"]
    
    # Select households that own/share non-ag business (nna01 == 1)
    df_nna_yes = df_nna[df_nna["nna01"] == 1]
    
    # Merge with vlh to get total times robbed since 2005
    df_merged = df_nna_yes.merge(df_vlh[["folio", "vlh18a"]], on="folio", how="inner")
    
    # Merge with portad to get state information
    df_merged = df_merged.merge(df_portad[["folio", "ent"]], on="folio", how="inner")
    
    # Compute average of vlh18a ignoring NaN
    avg_vlh18a = df_merged["vlh18a"].mean()
    
    # Filter households with vlh18a greater than the average
    result = df_merged[df_merged["vlh18a"] > avg_vlh18a][["folio", "ent", "vlh18a"]]
    
    return result