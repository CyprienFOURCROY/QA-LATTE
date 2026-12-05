import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_se = tables["ii_se"]
    
    # Merge vlh and se on folio
    df_vs = pd.merge(df_vlh, df_se, on="folio", how="inner")
    
    # Filter households that entered force rob in HH: Yes, into the dwelling you currently live in
    # and borrowed helped HH events
    df_filtered = df_vs[(df_vs["vlh12a"] == 1) & (df_vs["se05_1a"] == 1)]
    
    # Merge with portad to get state and age
    df_merged = pd.merge(df_filtered, df_portad[["folio", "ent", "edad"]], on="folio", how="inner")
    
    # Compute overall average age
    overall_avg = df_merged["edad"].mean()
    
    # Compute average age per state
    df_group = df_merged.groupby("ent", as_index=False)["edad"].mean().rename(columns={"edad": "average_age"})
    
    # Filter states with average age greater than overall average
    result = df_group[df_group["average_age"] > overall_avg]
    
    return result