import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_inr = tables["ii_inr"]
    df_portad = tables["ii_portad"]
    
    # Treat missing values as 0
    df_inr = df_inr.copy()
    df_inr["inr03a"] = df_inr["inr03a"].fillna(0)
    
    # Sum per household
    household_totals = df_inr.groupby("folio", as_index=False)["inr03a"].sum()
    
    # Merge with state information
    merged = household_totals.merge(df_portad[["folio", "ent"]], on="folio", how="left")
    
    # Compute maximum per state
    result = merged.groupby("ent", as_index=False)["inr03a"].max()
    result = result.rename(columns={"inr03a": "max_dairy_quantity"})
    
    return result