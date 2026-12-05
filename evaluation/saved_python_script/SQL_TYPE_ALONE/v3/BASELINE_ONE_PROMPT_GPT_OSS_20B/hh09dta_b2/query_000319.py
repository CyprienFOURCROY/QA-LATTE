import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_vlh = tables["ii_vlh"]
    
    # Merge household and individual data to get motor vehicle ownership
    df_merged = pd.merge(df_portad, df_ah, on=["folio", "ls"], how="inner")
    
    # Filter households where motor vehicle is owned
    df_merged = df_merged[df_merged["ah03d"] == 1]
    
    # Merge with household-level robbery data
    df_final = pd.merge(df_merged, df_vlh[["folio", "vlh18a"]], on="folio", how="inner")
    
    # Compute mean of vlh18a per state, ignoring NaNs
    mean_by_state = df_final.groupby("ent")["vlh18a"].mean()
    
    # Find maximum of these means
    max_val = mean_by_state.max()
    
    return pd.DataFrame({"max_average_vlh18a": [max_val]})