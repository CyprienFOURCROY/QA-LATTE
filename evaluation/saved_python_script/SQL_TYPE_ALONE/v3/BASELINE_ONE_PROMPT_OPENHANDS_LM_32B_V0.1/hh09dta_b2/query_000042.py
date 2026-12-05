import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    
    # Filter households that have a value for "Last 12 months money owed credit/loans"
    df_debt = df_crh[df_crh["crh02_1"] == 1]
    
    # Calculate the average "Value money paid in pesos last 12 months" for households that have paid something
    df_paid = df_crh[df_crh["crh03_1"] == 1]
    avg_paid = df_paid["crh03_2"].mean()
    
    # Filter households with debt greater than the average paid amount
    df_filtered = df_debt[df_debt["crh02_2"] > avg_paid]
    
    # Sort by "Last 12 months money value in pesos owed credit/loans" in descending order
    df_sorted = df_filtered.sort_values(by="crh02_2", ascending=False)
    
    # Select the top 5 households
    df_top5 = df_sorted.head(5)
    
    # Select the required columns
    result = df_top5[["folio", "crh02_1", "crh02_2", "crh03_1", "crh03_2"]]
    
    return result