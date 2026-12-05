import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    
    # Filter for Oaxaca (ent == 20)
    # Note: The sample shows 'ent' as 20.0, so we compare with float 20.0
    df_oaxaca = df_portad[df_portad['ent'] == 20.0]
    
    # Filter for "Last 12 months money owed credit/loans" is "Value"
    # According to metadata, crh02_1: 1: Value, 2: Did not incur debts, 8: DK
    df_with_debt_info = df_oaxaca[df_oaxaca['crh02_1'] == 1.0]
    
    # Filter for "Value pesos total debts + interests" > 0
    # According to metadata, crh04_2 is the value
    df_filtered = df_with_debt_info[df_with_debt_info['crh04_2'] > 0]
    
    if df_filtered.empty:
        return pd.DataFrame(columns=["Household ID", "Value pesos total debts + interests"])
    
    # Calculate average of crh04_2 over these filtered households
    avg_debt = df_filtered['crh04_2'].mean()
    
    # Filter for households where debt > average
    df_above_avg = df_filtered[df_filtered['crh04_2'] > avg_debt]
    
    # Sort by debt descending
    df_sorted = df_above_avg.sort_values(by='crh04_2', ascending=False)
    
    # Select required columns and rename
    result = df_sorted[['folio', 'crh04_2']].copy()
    result.columns = ["Household ID", "Value pesos total debts + interests"]
    
    return result