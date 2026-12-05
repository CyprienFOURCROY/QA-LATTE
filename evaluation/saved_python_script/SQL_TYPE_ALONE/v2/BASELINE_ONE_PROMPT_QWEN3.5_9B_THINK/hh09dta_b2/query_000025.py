import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    
    # Merge the tables on folio
    merged = df_portad.merge(df_in, on='folio', how='inner')
    
    # Filter: Liconsa Milk = Yes (in03a == 1) and Age >= 18
    filtered = merged[(merged['in03a'] == 1) & (merged['edad'] >= 18)]
    
    # Calculate average for each state
    state_avg = filtered.groupby('ent')['in02a10'].agg(['mean', 'count']).reset_index()
    state_avg.columns = ['ent', 'avg_in02a10', 'count']
    
    # Calculate overall average
    overall_avg = filtered['in02a10'].mean()
    
    # Filter states where average >= overall average
    result = state_avg[state_avg['avg_in02a10'] >= overall_avg]
    
    # Sort by average descending
    result = result.sort_values('avg_in02a10', ascending=False)
    
    # Select only ent and avg_in02a10 columns
    result = result[['ent', 'avg_in02a10']]
    
    return result