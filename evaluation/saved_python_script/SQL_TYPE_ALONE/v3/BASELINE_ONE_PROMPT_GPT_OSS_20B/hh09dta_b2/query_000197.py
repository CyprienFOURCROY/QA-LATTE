import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_portad = tables["ii_portad"]
    # Filter households with "Last 12 months money owed credit/loans" == "Value" (crh02_1 == 1)
    df_filtered = df_crh[df_crh["crh02_1"] == 1].copy()
    # Compute average of "Value pesos total debts + interests" (crh04_2), ignoring NaNs
    avg_crh04_2 = df_filtered["crh04_2"].mean(skipna=True)
    # Select households with crh04_2 greater than the average
    df_selected = df_filtered[df_filtered["crh04_2"] > avg_crh04_2].copy()
    # Merge with ii_portad to get state information
    df_merged = df_selected.merge(df_portad[["folio", "ent"]], on="folio", how="left")
    # Keep only required columns
    result = df_merged[["folio", "ent", "crh04_2"]].copy()
    # Sort by crh04_2 descending and take top 10
    result = result.sort_values(by="crh04_2", ascending=False).head(10)
    # Rename columns as requested
    result = result.rename(columns={
        "folio": "Household ID",
        "ent": "State",
        "crh04_2": "Value pesos total debts + interests"
    })
    return result.reset_index(drop=True)