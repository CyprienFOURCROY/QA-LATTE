import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]
    
    # Merge household asset data with credit data on household ID
    merged = df_ah.merge(df_crh[['folio', 'crh02_1', 'crh02_2']], on='folio', how='inner')
    
    # Filter households that own a motor vehicle and have a value for credit owed
    filtered = merged[(merged['ah03d'] == 1) & (merged['crh02_1'] == 1)]
    
    # Merge with demographic data to get state information
    merged2 = filtered.merge(df_portad[['folio', 'ls', 'ent']], on=['folio', 'ls'], how='inner')
    
    # Compute average credit value per state, ignoring missing values
    avg_by_state = merged2.groupby('ent')['crh02_2'].mean().reset_index()
    
    # Keep states with average > 5000 and select top 5 by average
    result = (
        avg_by_state[avg_by_state['crh02_2'] > 5000]
        .sort_values('crh02_2', ascending=False)
        .head(5)
        .rename(columns={'ent': 'State', 'crh02_2': 'average_value'})
        [['State', 'average_value']]
    )
    
    return result