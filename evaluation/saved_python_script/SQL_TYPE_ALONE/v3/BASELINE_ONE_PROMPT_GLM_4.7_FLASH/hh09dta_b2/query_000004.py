import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_inr = tables["ii_inr"]
    
    # Filter for households where "Last 12 months HHM produce/sell dairy food" is "Yes" (1)
    # The column 'inr02a' is float32, so we compare to 1.0
    df_dairy = df_inr[df_inr['inr02a'] == 1.0]
    
    # Group by State (ent) and count the number of unique households (folio)
    # We use nunique() to count distinct households per state
    state_counts = df_dairy.groupby('ent')['folio'].nunique().reset_index()
    state_counts.columns = ['ent', 'count']
    
    # Find the state with the highest count
    # idxmax() returns the index of the maximum value
    max_state = state_counts.loc[state_counts['count'].idxmax(), 'ent']
    max_count = state_counts.loc[state_counts['count'].idxmax(), 'count']
    
    # Return the result as a DataFrame
    return pd.DataFrame({
        'state': [max_state],
        'count': [max_count]
    })