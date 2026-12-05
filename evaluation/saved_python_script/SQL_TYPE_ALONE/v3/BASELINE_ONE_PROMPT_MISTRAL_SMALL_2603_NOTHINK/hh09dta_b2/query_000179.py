import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    
    # Group by state and find max age in each state
    max_ages_by_state = df_portad.groupby('ent')['edad'].max().reset_index()
    
    # Sort by max age descending and take top 5
    top_5_states = max_ages_by_state.nlargest(5, 'edad')
    
    # Rename columns for clarity
    result = top_5_states.rename(columns={'ent': 'State', 'edad': 'Max_Age'})
    
    return result