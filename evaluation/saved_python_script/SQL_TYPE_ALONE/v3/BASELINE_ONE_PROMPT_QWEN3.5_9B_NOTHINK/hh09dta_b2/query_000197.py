import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    
    # Merge portad and crh on folio
    merged = pd.merge(df_portad, df_crh, on="folio", how="inner")
    
    # Filter where crh02_1 is 1 (Value)
    # Note: The sample shows crh02_1 as 1.0, 2.0, etc. We filter for 1.0
    filtered = merged[merged["crh02_1"] == 1.0]
    
    if filtered.empty:
        return pd.DataFrame(columns=["Household ID", "State", "Value pesos total debts + interests"])
    
    # Calculate average of crh04_2 (Value pesos total debts + interests) ignoring NaN
    avg_debts = filtered["crh04_2"].mean()
    
    # Filter households where crh04_2 > avg_debts
    high_debt = filtered[filtered["crh04_2"] > avg_debt]
    
    # Sort by crh04_2 descending and take top 10
    top_10 = high_debt.nlargest(10, "crh04_2")
    
    # Select required columns and rename
    result = top_10[["folio", "ent", "crh04_2"]].copy()
    result.columns = ["Household ID", "State", "Value pesos total debts + interests"]
    
    return result