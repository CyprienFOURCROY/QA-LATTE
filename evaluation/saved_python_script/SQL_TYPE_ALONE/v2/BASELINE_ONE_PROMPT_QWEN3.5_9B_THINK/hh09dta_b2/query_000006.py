import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    
    # Merge tables on folio
    df_merged = pd.merge(df_portad, df_in, on="folio", how="inner")
    
    # Calculate average amount for the specific subset
    # Subset conditions:
    # 1. in03a == 3 (No Liconsa Milk)
    # 2. edad >= 18
    # 3. in02a10 > 0
    
    subset_mask = (df_merged["in03a"] == 3) & (df_merged["edad"] >= 18) & (df_merged["in02a10"] > 0)
    
    avg_amount = df_merged.loc[subset_mask, "in02a10"].mean()
    
    # Final selection conditions:
    # 1. in02a10 > 0
    # 2. edad >= 18
    # 3. in02a10 > avg_amount
    
    final_mask = (df_merged["in02a10"] > 0) & (df_merged["edad"] >= 18) & (df_merged["in02a10"] > avg_amount)
    
    df_result = df_merged.loc[final_mask]
    
    # Sort by amount descending and take top 10
    df_result = df_result.sort_values(by="in02a10", ascending=False).head(10)
    
    # Select required columns
    df_result = df_result[["folio", "in02a10"]]
    
    # Rename columns
    df_result = df_result.rename(columns={"folio": "Household ID", "in02a10": "Amount received directly Other Government Program"})
    
    return df_result