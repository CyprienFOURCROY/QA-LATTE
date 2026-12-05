import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]
    
    # Filter households where "Feel safe at home?" is "Unsafe" or "Very unsafe"
    unsafe_households = df_vlh[df_vlh["vlh04"].isin([3, 4])]
    
    # Calculate the average "Last 12 months money value in pesos owed credit/loans" for unsafe households
    avg_debt_unsafe = unsafe_households.merge(df_crh, on="folio")["crh03_2"].mean()
    
    # Find households with debt greater than the average
    result = df_crh[df_crh["crh03_2"] > avg_debt_unsafe][["folio", "crh03_2"]]
    
    # Merge with vlh to get "Feel safe at home?"
    result = result.merge(df_vlh[["folio", "vlh04"]], on="folio")
    
    # Rename columns for clarity
    result = result.rename(columns={"vlh04": "feel_safe_at_home"})
    
    return result