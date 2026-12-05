import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Extract relevant tables
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]
    
    # Merge tables on Household ID (folio)
    df_merged = pd.merge(df_crh, df_vlh, on="folio", how="inner")
    
    # Filter for households where "Feel safe at home?" is Unsafe (3) or Very unsafe (4)
    # "ignoring missing values" -> dropna on vlh04
    safe_mask = df_merged["vlh04"].isin([3, 4])
    df_safe = df_merged[safe_mask].copy()
    
    # Calculate the average "Last 12 months money value in pesos owed credit/loans" (crh02_2)
    # ignoring missing values in crh02_2
    avg_debt = df_safe["crh02_2"].mean()
    
    # Filter for households where debt is greater than the average
    result_mask = df_safe["crh02_2"] > avg_debt
    result_df = df_safe[result_mask]
    
    # Select required columns
    # "Household ID" -> folio
    # "Last 12 months money value in pesos owed credit/loans" -> crh02_2
    # "Feel safe at home?" -> vlh04
    final_df = result_df[["folio", "crh02_2", "vlh04"]]
    
    return final_df