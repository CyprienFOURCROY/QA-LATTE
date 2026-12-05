import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Load the relevant tables
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    
    # Filter households where "Last 12 months money owed credit/loans" is "Value"
    filtered_crh = df_crh[df_crh['crh02_1'] == 1]
    
    # Merge with portad to get state information
    merged_df = pd.merge(filtered_crh, df_portad[['folio', 'ent']], on='folio')
    
    # Calculate the average "Last 12 months money value in pesos owed credit/loans" per state
    avg_debt_by_state = merged_df.groupby('ent')['crh02_2'].mean().reset_index()
    
    # Filter states with average debt >= 2000
    valid_states = avg_debt_by_state[avg_debt_by_state['crh02_2'] >= 2000]
    
    # Get the count of households per state
    count_by_state = merged_df.groupby('ent').size().reset_index(name='count')
    
    # Merge the average debt and count dataframes
    result = pd.merge(valid_states, count_by_state, on='ent')
    
    # Sort by average debt in descending order and select top 5
    result = result.sort_values(by='crh02_2', ascending=False).head(5)
    
    # Rename columns for clarity
    result = result.rename(columns={'ent': 'state', 'crh02_2': 'average_debt'})
    
    return result