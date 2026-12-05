import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_vlh = tables["ii_vlh"]
    
    # Merge portad and ah on folio and ls
    df_merged = pd.merge(df_portad, df_ah, on=["folio", "ls"], how="inner")
    # Merge with vlh on folio
    df_merged = pd.merge(df_merged, df_vlh, on="folio", how="inner")
    
    # Filter conditions
    condition = (df_merged["edad"] > 60) & (df_merged["vlh01j_1"] == 1)
    filtered = df_merged.loc[condition, "ah04a_2"]
    
    avg_value = filtered.mean()
    
    return pd.DataFrame({"average_value_living_house": [avg_value]})