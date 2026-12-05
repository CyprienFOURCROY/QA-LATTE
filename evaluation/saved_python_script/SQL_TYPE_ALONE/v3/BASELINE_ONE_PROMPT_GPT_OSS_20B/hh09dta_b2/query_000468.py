import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_se = tables["ii_se"]
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    
    # Merge household-level data with respondent-level data (ls=1)
    df_merged = (
        df_se.merge(df_portad, on="folio", how="inner")
        .merge(df_ah, on=["folio", "ls"], how="inner")
    )
    
    # Filter households with lost viv/neg natural disaster (se01d == 1)
    df_filtered = df_merged[df_merged["se01d"] == 1]
    
    # Filter respondents who own motor vehicle (ah03d == 1)
    df_filtered = df_filtered[df_filtered["ah03d"] == 1]
    
    # Compute average age among these households
    avg_age = df_filtered["edad"].mean()
    
    # Keep only those with age greater than average
    df_filtered = df_filtered[df_filtered["edad"] > avg_age]
    
    # Select required columns and rename
    result = (
        df_filtered[["folio", "edad", "ah04d_2"]]
        .rename(columns={"folio": "Household ID", "edad": "Age Interviewed", "ah04d_2": "Value motor vehicle"})
        .sort_values(by="Age Interviewed", ascending=False)
        .head(10)
        .reset_index(drop=True)
    )
    
    return result