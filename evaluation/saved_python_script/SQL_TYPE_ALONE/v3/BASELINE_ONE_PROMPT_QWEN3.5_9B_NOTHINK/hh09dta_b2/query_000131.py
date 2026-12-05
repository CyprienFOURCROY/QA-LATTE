import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    
    # Merge portad and ah on folio
    merged = pd.merge(df_portad, df_ah, on='folio', how='inner')
    
    # Filter for "Value electronic device?" == 1 (Yes)
    # Note: The schema shows 'ah03e' as the boolean flag and 'ah04e_2' as the value.
    # The metadata says ah03e: 1=Yes, 3=No.
    mask_yes = merged['ah03e'] == 1.0
    
    # Filter for "Value electronic device" > 0
    # The column is 'ah04e_2'. We need to handle potential NaNs.
    mask_value = merged['ah04e_2'] > 0.0
    
    # Combine conditions
    filtered = merged[mask_yes & mask_value]
    
    # Group by State ('ent')
    grouped = filtered.groupby('ent')['ah04e_2'].agg(['mean', 'count'])
    
    # Filter groups with at least 3 households
    grouped = grouped[grouped['count'] >= 3]
    
    # Filter groups where average value > 1000
    grouped = grouped[grouped['mean'] > 1000]
    
    # Sort by average value descending
    grouped = grouped.sort_values('mean', ascending=False)
    
    # Select top 10
    top_10 = grouped.head(10)
    
    # Rename columns to match expected output format (state, average, count)
    result = top_10.rename(columns={'mean': 'average_value', 'count': 'num_households'})
    
    # Reset index to make 'ent' a column
    result = result.reset_index()
    
    return result