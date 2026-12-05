import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    
    # Merge the tables on 'folio' to get state information along with asset values
    merged_df = pd.merge(df_portad, df_ah, on='folio')
    
    # Filter out rows where 'Value living house' is missing or not applicable
    valid_values = merged_df[merged_df['ah04a_1'] == 1]
    
    # Group by 'State' and find the maximum 'Value living house' for each state
    max_values_by_state = valid_values.groupby('ent')['ah04a_2'].max().reset_index()
    
    # Sort the states by their maximum 'Value living house' in descending order
    sorted_max_values = max_values_by_state.sort_values(by='ah04a_2', ascending=False)
    
    # Get the top 5 states with the highest maximum 'Value living house'
    top_5_states = sorted_max_values.head(5)
    
    # Rename columns for clarity
    result = top_5_states.rename(columns={'ent': 'State', 'ah04a_2': 'Max_Value_Living_House'})
    
    return result