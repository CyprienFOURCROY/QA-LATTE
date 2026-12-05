import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    
    # Filter households where 'rel' (Result Interview) is 20
    filtered_df = df_portad[df_portad['rel'] == 20]
    
    # Group by 'ent' (State) and count occurrences
    state_counts = filtered_df.groupby('ent').size().reset_index(name='count')
    
    # Sort by count in descending order and take the top 5
    top_5_states = state_counts.sort_values('count', ascending=False).head(5)
    
    # Rename columns to match expected output format (optional but good practice)
    # The question asks for "Which 5 values of State" and "that number".
    # We will return 'ent' as the state value and 'count' as the number.
    
    return top_5_states