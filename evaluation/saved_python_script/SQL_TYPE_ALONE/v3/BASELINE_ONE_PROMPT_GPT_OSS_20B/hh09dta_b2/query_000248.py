import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_se = tables["ii_se"]
    
    # Merge tables on 'folio'
    df_merged = df_portad.merge(df_vlh, on="folio", how="inner")
    df_merged = df_merged.merge(df_se, on="folio", how="inner")
    
    # Filter households with window bars street = Yes (1) and lost viv/neg natural disaster = Yes (1)
    df_filtered = df_merged[(df_merged["vlh07b"] == 1) & (df_merged["se01d"] == 1)]
    
    # Compute overall average age
    overall_avg = df_filtered["edad"].mean()
    
    # Compute average age per state
    state_avg = (
        df_filtered
        .groupby("ent")["edad"]
        .mean()
        .reset_index(name="average_age")
    )
    
    # Filter states with average age greater than overall average
    state_filtered = state_avg[state_avg["average_age"] > overall_avg]
    
    # Get top 5 states by highest average age
    result = state_filtered.sort_values(
        by="average_age", ascending=False
    ).head(5).reset_index(drop=True)
    
    return result