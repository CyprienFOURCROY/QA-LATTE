import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    
    # Filter households whose "Last 12 months money owed credit/loans" is "Value"
    df_filtered = df_crh[df_crh["crh02_1"] == 1]
    
    # Group by "folio" and compute total "Last 12 months money value in pesos owed credit/loans"
    df_grouped = df_filtered.groupby("folio")["crh02_2"].sum().reset_index()
    
    # Filter households with at least 50 households and total "Last 12 months money value in pesos owed credit/loans" greater than 100000
    df_result = df_grouped[df_grouped["crh02_2"] > 100000].groupby("folio")["crh02_2"].sum().reset_index()
    
    # Rank households by total "Last 12 months money value in pesos owed credit/loans"
    df_result["rank"] = df_result["crh02_2"].rank(ascending=False, method="min")
    
    # Select top 10 households
    df_result = df_result[df_result["rank"] <= 10]
    
    # Compute total "Last 12 months money value in pesos owed credit/loans" and total number of households for each household
    df_result["total_crh02_2"] = df_result["crh02_2"]
    df_result["total_crh02_1"] = df_result["crh02_1"].count()
    
    return df_result