import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    
    # Filter households where "Last 12 months HHM produce/sell dairy food" is "Yes"
    # inr02a: 1 = Yes, 3 = No
    mask_dairy = df_inr['inr02a'] == 1.0
    
    # Filter portad for these households
    # Note: folio is the key to join
    df_filtered = df_portad[df_portad['folio'].isin(df_inr[mask_dairy]['folio'])]
    
    # Get unique states among these households
    states = df_filtered['ent'].unique()
    
    results = []
    
    for state in states:
        # Filter for the specific state
        df_state = df_filtered[df_filtered['ent'] == state]
        
        # Merge with inr data for these households
        # We need to sum 'inr03a' (quantity sold: dairy products) for each household
        # Missing values count as 0, so we can just sum directly after filling NaN with 0
        df_state_inr = df_inr[df_inr['folio'].isin(df_state['folio'])]
        
        # Calculate total quantity sold for dairy products per household
        # inr03a is the column for "Last 12 months quantity sold: dairy products"
        df_state_inr['total_dairy_sold'] = df_state_inr['inr03a'].fillna(0)
        
        # Group by folio and sum to get total per household (though inr seems to be per household already)
        # The sample shows one row per folio in inr, so we can just sum the column for the group
        household_totals = df_state_inr.groupby('folio')['total_dairy_sold'].sum()
        
        # Calculate average across these households
        avg_dairy = household_totals.mean()
        results.append({'state': state, 'average_dairy_sold': avg_dairy})
    
    result_df = pd.DataFrame(results)
    
    # If no households match, return empty dataframe with correct columns
    if len(result_df) == 0:
        return pd.DataFrame(columns=['state', 'average_dairy_sold'])
    
    return result_df