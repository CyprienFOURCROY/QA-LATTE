import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_vlh = tables["ii_vlh"]
    df_se = tables["ii_se"]
    
    # Filter by Individual ID and State
    df_filtered = df_portad[(df_portad["ls"] == "01") & (df_portad["ent"] == 20)]
    
    # Merge with other tables on folio
    df_merged = df_filtered.merge(df_nna, on="folio", how="inner") \
                           .merge(df_vlh, on="folio", how="inner") \
                           .merge(df_se, on="folio", how="inner")
    
    # Apply remaining filters
    df_final = df_merged[(df_merged["vlh04"] == 3) & (df_merged["se01b"] == 1)]
    
    # Compute average, ignoring NaNs
    avg_nna02 = df_final["nna02"].mean()
    
    return pd.DataFrame({"average_nna02": [avg_nna02]})