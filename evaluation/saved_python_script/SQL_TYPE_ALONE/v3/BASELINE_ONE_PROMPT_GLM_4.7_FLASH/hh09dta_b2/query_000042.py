import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    
    # Calculate the average payment value
    # Filter where crh03_1 is 1 (Value) and calculate mean of crh03_2
    mask_payment = df_crh['crh03_1'] == 1
    avg_payment = df_crh.loc[mask_payment, 'crh03_2'].mean()
    
    # Filter for households with crh02_1 == 1 (Value) and crh02_2 > avg_payment
    mask_owed = df_crh['crh02_1'] == 1
    condition = mask_owed & (df_crh['crh02_2'] > avg_payment)
    df_filtered = df_crh[condition]
    
    # Sort by crh02_2 descending and take top 5
    df_top5 = df_filtered.sort_values(by='crh02_2', ascending=False).head(5)
    
    # Select required columns
    result = df_top5[['folio', 'crh02_1', 'crh02_2', 'crh03_1', 'crh03_2']]
    
    return result