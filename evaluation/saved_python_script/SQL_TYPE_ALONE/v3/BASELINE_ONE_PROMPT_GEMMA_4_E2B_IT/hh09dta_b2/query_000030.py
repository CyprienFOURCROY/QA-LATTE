import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    
    # Filter for households where "Total debts + interests" (crh04_1) is "Value"
    filtered_df = df_crh[df_crh['crh04_1'] == 'Value']
    
    # Select the column "Value pesos total debts + interests" (crh04_2)
    debt_values = filtered_df['crh04_2']
    
    # Calculate the average, ignoring missing values (NaNs)
    average_debt = debt_values.mean()
    
    return pd.DataFrame({"average_Value_pesos_total_debts_interests": [average_debt]})