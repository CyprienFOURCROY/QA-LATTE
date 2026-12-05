import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    
    # Filter for households where "Total debts + interests" is "Value" (crh04_1 == 1)
    mask = df_crh['crh04_1'] == 1
    values = df_crh.loc[mask, 'crh04_2']
    
    # Calculate the average, ignoring missing values
    average = np.nanmean(values)
    
    return pd.DataFrame({"average_debts_interests": [average]})