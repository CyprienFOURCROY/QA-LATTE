import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    
    # Filter households with "Value" in "Last 12 months money owed credit/loans"
    filtered_crh = df_crh[df_crh['crh02_1'] == 1]
    
    # Merge with portad to get state and age information
    merged_df = pd.merge(filtered_crh, df_portad, on='folio')
    
    # Calculate average "Last 12 months money value in pesos owed credit/loans" and "Age Interviewed" per state
    result = merged_df.groupby('ent').agg({
        'crh02_2': 'mean',
        'edad': 'mean'
    }).reset_index()
    
    # Sort by average "Last 12 months money value in pesos owed credit/loans" in descending order
    result = result.sort_values(by='crh02_2', ascending=False)
    
    # Select top 5 states
    top_5_states = result.head(5)
    
    # Rename columns for clarity
    top_5_states = top_5_states.rename(columns={
        'ent': 'state',
        'crh02_2': 'avg_credit_owed',
        'edad': 'avg_age'
    })
    
    return top_5_states