import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_inr = tables["ii_inr"]
    df_ah = tables["ii_ah"]
    
    # Select households where last 12 months HHM produce/sell dairy food is Yes (value 1)
    eligible_folios = df_inr.loc[df_inr["inr02a"] == 1, "folio"]
    
    # Filter AH records for eligible households
    df_ah_filtered = df_ah[df_ah["folio"].isin(eligible_folios)].copy()
    
    # Replace missing values in electronic device value with 0
    df_ah_filtered["ah04e_2"] = df_ah_filtered["ah04e_2"].fillna(0)
    
    # Sum electronic device value per household
    household_totals = df_ah_filtered.groupby("folio")["ah04e_2"].sum()
    
    # Compute average across households
    avg_value = household_totals.mean()
    
    return pd.DataFrame({"average_value_electronic_device": [avg_value]})