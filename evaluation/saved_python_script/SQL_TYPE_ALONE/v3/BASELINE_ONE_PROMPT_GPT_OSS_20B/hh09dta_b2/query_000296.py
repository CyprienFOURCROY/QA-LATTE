import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_portad = tables["ii_portad"]
    
    # Filter households with "Total debts + interests" as Value (crh04_1 == 1)
    df_filtered = df_crh[df_crh["crh04_1"] == 1]
    
    # Merge with portad to get state information
    df_merged = df_filtered.merge(df_portad[["folio", "ent"]], on="folio", how="inner")
    
    # Compute average of crh04_2 per state, ignoring NaNs
    avg_by_state = (
        df_merged.groupby("ent")["crh04_2"]
        .mean()
        .reset_index()
        .rename(columns={"crh04_2": "average_value"})
    )
    
    # Filter states with average > 10000
    avg_filtered = avg_by_state[avg_by_state["average_value"] > 10000]
    
    # Get top 5 states by highest average
    result = avg_filtered.sort_values(
        by="average_value", ascending=False
    ).head(5).reset_index(drop=True)
    
    return result