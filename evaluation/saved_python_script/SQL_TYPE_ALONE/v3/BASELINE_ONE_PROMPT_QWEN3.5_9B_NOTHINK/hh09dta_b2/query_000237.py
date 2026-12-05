import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_crh = tables["ii_crh"]
    
    # Filter households where "Last 12 months HHM produce/sell dairy food" is "Yes"
    # inr02a: 1 = Yes, 3 = No
    mask_dairy = df_inr["inr02a"] == 1.0
    
    # Filter households where "Total debts + interests" is "Value"
    # crh04_1: 1 = Value, 8 = DK
    mask_debt_value = df_crh["crh04_1"] == 1.0
    
    # Combine masks to get the subset of households
    combined_mask = mask_dairy & mask_debt_value
    
    # Get the subset of data
    subset_inr = df_inr[mask_dairy]
    subset_crh = df_crh[mask_debt_value]
    
    # Merge on folio
    merged = pd.merge(subset_inr, subset_crh, on="folio", how="inner")
    
    # Compute average "Value pesos total debts + interests" (crh04_2)
    # ignoring missing values
    avg_debt = merged["crh04_2"].mean()
    
    # Filter households where debt > average
    final_df = merged[merged["crh04_2"] > avg_debt]
    
    # Select required columns: Household ID (folio) and Value pesos total debts + interests (crh04_2)
    result = final_df[["folio", "crh04_2"]]
    
    return result