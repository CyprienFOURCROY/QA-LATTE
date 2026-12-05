import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_nna = tables["ii_nna"]
    
    # Merge household-level tables
    df_household = df_vlh.merge(df_nna, on="folio", how="inner")
    
    # Filter households that satisfy the conditions
    df_household_filtered = df_household[(df_household["vlh04"] == 1) & (df_household["nna01"] == 1)]
    
    # Count number of interviewed persons per qualifying household
    counts = (
        df_portad[df_portad["folio"].isin(df_household_filtered["folio"])]
        .groupby("folio")
        .size()
        .reset_index(name="person_count")
    )
    
    # Compute average of the counts
    avg_count = counts["person_count"].mean()
    
    return pd.DataFrame({"average_person_count": [avg_count]})