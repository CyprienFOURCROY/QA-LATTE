import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_su = tables["ii_su"]
    
    # Filter households with "Last 12 months money owed credit/loans" = Value (crh02_1 == 1)
    df_filtered = df_crh[df_crh["crh02_1"] == 1]
    
    # Merge with su table on folio
    df_merged = df_filtered.merge(df_su, on="folio", how="inner")
    
    # Keep only rows with non-missing su01
    df_merged = df_merged[df_merged["su01"].notna()]
    
    # Group by su01 and compute mean of su237, ignoring NaNs
    result = (
        df_merged
        .groupby("su01", as_index=False)["su237"]
        .mean()
        .rename(columns={"su237": "average_expense_workers"})
    )
    
    # Sort from highest to lowest average expense
    result = result.sort_values(by="average_expense_workers", ascending=False).reset_index(drop=True)
    
    return result