import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    
    # Join tables on folio
    df = df_portad.merge(df_inr, on='folio', how='left')
    
    # Calculate crafts total per household (inr04f), treating NaN as 0
    df['crafts_total'] = df['inr04f'].fillna(0)
    
    # Get max crafts total per household per state
    df_max_per_household = df.groupby(['ent', 'folio'])['crafts_total'].max().reset_index()
    
    # Get max crafts total per state
    state_max = df_max_per_household.groupby('ent')['crafts_total'].max().reset_index()
    state_max.columns = ['ent', 'max_crafts_per_household']
    
    # Calculate average of household totals where total > 0
    df_positive = df[df['crafts_total'] > 0]
    avg_positive = df_positive['crafts_total'].mean()
    
    # Filter states where max > average
    result = state_max[state_max['max_crafts_per_household'] > avg_positive]
    
    # Sort by max_crafts_per_household descending
    result = result.sort_values('max_crafts_per_household', ascending=False)
    
    # Return as DataFrame
    return result[['ent', 'max_crafts_per_household']]