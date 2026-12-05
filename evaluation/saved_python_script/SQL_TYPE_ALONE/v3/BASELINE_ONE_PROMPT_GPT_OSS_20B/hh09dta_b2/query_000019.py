import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]
    
    # Total electronic device value per household (treat NaN as 0)
    household_value = (
        df_ah[['folio', 'ah04e_2']]
        .fillna(0)
        .groupby('folio', as_index=False)['ah04e_2']
        .sum()
        .rename(columns={'ah04e_2': 'total_value_electronic_device'})
    )
    
    # Flag households that have at least one individual with electronic device
    household_has_device = (
        df_ah[['folio', 'ah03e']]
        .groupby('folio', as_index=False)['ah03e']
        .apply(lambda x: (x == 1).any())
        .rename(columns={'ah03e': 'has_electronic_device'})
    )
    
    # Merge and filter households with device
    households = (
        household_value
        .merge(household_has_device, on='folio')
        .query('has_electronic_device == True')
    )
    
    # Merge with state information
    households = households.merge(df_portad[['folio', 'ent']], on='folio', how='left')
    
    # Compute average total value per state
    state_avg = (
        households
        .groupby('ent', as_index=False)['total_value_electronic_device']
        .mean()
        .rename(columns={'total_value_electronic_device': 'average_value_electronic_device'})
        .sort_values('average_value_electronic_device', ascending=False)
        .head(10)
    )
    
    return state_avg[['ent', 'average_value_electronic_device']]