import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_se = tables["ii_se"]
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_nna = tables["ii_nna"]
    
    # Filter households where HHM owns motor vehicle (Yes) and had disease/accident/hospital in last 5 years (Yes)
    df_filtered = df_ah[df_ah["ah03d"] == 1].merge(df_se[["folio", "se01b"]], on="folio", how="left")
    df_filtered = df_filtered[df_filtered["se01b"] == 1]
    
    # Compute average Value motor vehicle (ah04d_2) ignoring NaNs
    avg_val = df_filtered["ah04d_2"].mean(skipna=True)
    
    # Keep households with Value motor vehicle less than average
    df_filtered = df_filtered[df_filtered["ah04d_2"] < avg_val]
    
    # Merge with other tables to get all recorded information
    df_result = df_filtered.merge(df_portad, on=["folio", "ls"], how="left")
    df_result = df_result.merge(df_inr, on=["folio", "ls"], how="left")
    df_result = df_result.merge(df_nna, on="folio", how="left")
    
    return df_result