import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    
    # Filter rows where 'crh04_1' is '1' (Value)
    # Note: The sample shows '1' as a float (1.0), but the metadata says '1: Value'.
    # We assume the stored value is 1.0 for 'Value'.
    filtered_df = df_crh[df_crh['crh04_1'] == 1.0]
    
    # Select the column for total debts + interests
    # Column name: 'crh04_2'
    # Ignore missing values (NaN)
    total_debts = filtered_df['crh04_2'].dropna()
    
    # Calculate average
    if len(total_debts) == 0:
        avg_value = 0.0
    else:
        avg_value = total_debts.mean()
    
    return pd.DataFrame({"average_total_debts": [avg_value]})