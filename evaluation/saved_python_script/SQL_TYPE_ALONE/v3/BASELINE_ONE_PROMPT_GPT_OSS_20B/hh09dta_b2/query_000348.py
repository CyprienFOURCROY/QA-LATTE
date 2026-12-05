import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_ah = tables["ii_ah"]
    
    # Merge household-level data
    df = df_ah.merge(df_crh[['folio', 'crh04_1', 'crh04_2']], on='folio', how='inner')
    
    # Filter households where motor vehicle is "No" and total debts + interests is "Value"
    df = df[(df['ah03d'] == 3) & (df['crh04_1'] == 1)]
    
    # Keep unique households
    households = df[['folio', 'crh04_2']].drop_duplicates(subset='folio')
    
    # Merge to get state information
    households = households.merge(df_portad[['folio', 'ent']], on='folio', how='left')
    
    # Compute average debt value per state, ignoring NaNs
    state_avg = households.groupby('ent')['crh04_2'].mean()
    
    # States with average debt > 5000
    states_to_keep = state_avg[state_avg > 5000].index.tolist()
    
    # Filter individuals in those households and states
    filtered_portad = df_portad[
        df_portad['folio'].isin(households['folio']) &
        df_portad['ent'].isin(states_to_keep)
    ]
    
    # Compute average age
    avg_age = filtered_portad['edad'].mean()
    
    return pd.DataFrame({"average_age": [avg_age]})