import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    
    # Filter households where Liconsa Milk was received (Yes) and Age >= 18
    # in03a: 1 = Yes, 3 = No, 8 = DK
    mask_liconsa = df_in['in03a'] == 1
    mask_age = df_portad['edad'] >= 18
    
    # Merge to combine data
    merged = df_portad.merge(df_in, on='folio', how='inner')
    
    # Apply filters
    filtered = merged[mask_liconsa & mask_age]
    
    if filtered.empty:
        return pd.DataFrame(columns=['State', 'average_amount', 'count'])
    
    # Calculate average amount for Other Government Program (in02a10) ignoring NaN
    avg_amount = filtered['in02a10'].mean()
    
    # Filter states where average >= overall average
    state_stats = filtered.groupby('ent').agg({
        'in02a10': 'mean',
        'edad': 'count'  # count of households
    }).reset_index()
    
    # Rename columns for clarity in intermediate step
    state_stats.columns = ['State', 'average_amount', 'count']
    
    # Filter based on average
    state_stats = state_stats[state_stats['average_amount'] >= avg_amount]
    
    # Sort by average descending
    state_stats = state_stats.sort_values('average_amount', ascending=False)
    
    return state_stats