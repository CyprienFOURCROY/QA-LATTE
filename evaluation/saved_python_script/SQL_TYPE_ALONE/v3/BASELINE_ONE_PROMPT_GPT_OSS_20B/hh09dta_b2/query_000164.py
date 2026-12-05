import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    
    # Compute household total Value electronic device, treating NaN as 0
    household_totals = (
        df_ah.groupby("folio")["ah04e_2"]
        .apply(lambda s: s.fillna(0).sum())
        .reset_index(name="total_electronic_device")
    )
    
    # Merge with household state information
    merged = (
        df_portad[["folio", "ent"]]
        .merge(household_totals, on="folio", how="left")
        .fillna({"total_electronic_device": 0})
    )
    
    # Compute average per state
    result = (
        merged.groupby("ent", as_index=False)["total_electronic_device"]
        .mean()
        .rename(columns={"total_electronic_device": "average_value_electronic_device"})
        .sort_values("average_value_electronic_device", ascending=False)
    )
    
    return result