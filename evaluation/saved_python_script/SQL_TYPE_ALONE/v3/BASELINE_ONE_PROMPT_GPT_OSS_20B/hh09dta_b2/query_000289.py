import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]
    df_portad = tables["ii_portad"]
    
    # Filter households with motor vehicle = Yes (1) and total debts + interests = Value (1)
    df_ah_filtered = df_ah[df_ah["ah03d"] == 1]
    df_crh_filtered = df_crh[df_crh["crh04_1"] == 1]
    
    # Merge on folio
    df_merged = df_ah_filtered.merge(df_crh_filtered, on="folio", how="inner")
    
    # Merge with portad to get state
    df_merged = df_merged.merge(df_portad[["folio", "ent"]], on="folio", how="inner")
    
    # Compute average of crh04_2 per state, ignoring NaNs
    result = (
        df_merged
        .groupby("ent")["crh04_2"]
        .mean()
        .reset_index()
        .rename(columns={"crh04_2": "average_debts"})
        .sort_values("average_debts", ascending=False)
        .head(5)
    )
    
    return result