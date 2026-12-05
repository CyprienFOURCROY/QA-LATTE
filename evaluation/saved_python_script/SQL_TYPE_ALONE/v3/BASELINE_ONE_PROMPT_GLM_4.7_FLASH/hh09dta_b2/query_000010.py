import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Extract the relevant tables
    df_inr = tables['ii_inr']
    df_ah = tables['ii_ah']
    
    # Identify households where the HHM produces/sells dairy food (Value 1 = Yes)
    hhm_households = df_inr[df_inr['inr02a'] == 1]['folio'].unique()
    
    # Filter the asset table (ii_ah) for these households
    df_filtered = df_ah[df_ah['folio'].isin(hhm_households)]
    
    # Handle missing values in 'ah04e_2' (Value electronic device) by treating them as 0
    df_filtered['ah04e_2'] = df_filtered['ah04e_2'].fillna(0)
    
    # Calculate the total value of electronic devices for each household
    household_totals = df_filtered.groupby('folio')['ah04e_2'].sum()
    
    # Calculate the average of these household totals
    average_total = household_totals.mean()
    
    # Return the result as a DataFrame
    return pd.DataFrame({'average_value': [average_total]})