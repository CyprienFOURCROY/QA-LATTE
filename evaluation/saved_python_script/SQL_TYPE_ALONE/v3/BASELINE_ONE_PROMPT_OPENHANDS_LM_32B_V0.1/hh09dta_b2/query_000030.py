import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    
    # Filter rows where 'Total debts + interests' is 'Value'
    filtered_df = df_crh[df_crh['crh04_1'] == 1]
    
    # Calculate the mean of 'Value pesos total debts + interests'
    avg_debt = filtered_df['crh04_2'].mean()
    
    # Return the result as a DataFrame
    return pd.DataFrame({"average_total_debts_plus_interests": [avg_debt]})