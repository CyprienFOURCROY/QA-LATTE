import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]
    
    # Filter individuals with electronic device yes and non-missing value
    df_ah_filtered = df_ah[(df_ah["ah04e_1"] == 1) & (df_ah["ah04e_2"].notna())]
    
    # Aggregate by household: sum of electronic device values
    household_values = (
        df_ah_filtered
        .groupby("folio", as_index=False)["ah04e_2"]
        .sum()
        .rename(columns={"ah04e_2": "Value electronic device"})
    )
    
    # Compute average across these households
    avg_value = household_values["Value electronic device"].mean()
    
    # Filter households with value greater than average
    household_values = household_values[household_values["Value electronic device"] > avg_value]
    
    # Join with nna to get ownership of non-ag business
    household_values = household_values.merge(df_nna[["folio", "nna01"]], on="folio", how="left")
    
    # Keep households where nna01 == 1 (Yes)
    household_values = household_values[household_values["nna01"] == 1]
    
    # Sort by Value electronic device descending and take top 8
    result = household_values.sort_values(
        by="Value electronic device", ascending=False
    ).head(8)
    
    # Rename columns as requested
    result = result.rename(
        columns={
            "folio": "Household ID",
            "nna01": "HHM owns/shares non-ag business"
        }
    )
    
    return result[["Household ID", "Value electronic device", "HHM owns/shares non-ag business"]]