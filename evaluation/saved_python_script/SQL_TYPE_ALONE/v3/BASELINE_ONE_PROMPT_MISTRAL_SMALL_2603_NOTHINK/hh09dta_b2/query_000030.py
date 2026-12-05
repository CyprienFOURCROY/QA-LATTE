import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    
    # Filter rows where "Total debts + interests" is "Value" (1)
    mask = df_crh['crh04_1'] == 1.0
    filtered_df = df_crh[mask]
    
    # Get the values for "Value pesos total debts + interests" (crh04_2)
    values = filtered_df['crh04_2']
    
    # Calculate the average, ignoring NaN values
    avg_value = values.mean()
    
    # Return as a DataFrame
    return pd.DataFrame({"average_value_pesos_total_debts_interests": [avg_value]})