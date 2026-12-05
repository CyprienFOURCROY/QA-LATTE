import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Get the tables
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    
    # Merge on folio
    df_merged = df_portad.merge(df_inr, on='folio')
    
    # Filter where inr02j == 1 (Yes for fattening animals)
    df_filtered = df_merged[df_merged['inr02j'] == 1]
    
    # Count households per state
    state_counts = df_filtered.groupby('ent').size().reset_index(name='count')
    
    # Calculate average count across all states (before filtering for >= 5)
    avg_count = state_counts['count'].mean()
    
    # Filter states with at least 5 households AND count > average
    result = state_counts[
        (state_counts['count'] >= 5) & 
        (state_counts['count'] > avg_count)
    ]
    
    # Sort by count descending
    result = result.sort_values('count', ascending=False)
    
    # Return the result
    return result