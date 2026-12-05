import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    
    # Filter households where "Last 12 months HHM produce/sell fattening animals" is "Yes"
    # Column: inr02j, Value: 1
    mask = df_inr['inr02j'] == 1.0
    filtered_df = df_portad[mask]
    
    # Group by State (ent) and count households
    state_counts = filtered_df.groupby('ent').size().reset_index(name='count')
    
    # Calculate the average count across states
    avg_count = state_counts['count'].mean()
    
    # Filter states with count >= 5 AND count > avg_count
    result = state_counts[(state_counts['count'] >= 5) & (state_counts['count'] > avg_count)]
    
    # Sort by count descending
    result = result.sort_values('count', ascending=False)
    
    # Rename column to match expected output format if necessary, but keeping 'count' is fine as per instructions
    # The question asks for "the number of these households", so 'count' is appropriate.
    
    return result