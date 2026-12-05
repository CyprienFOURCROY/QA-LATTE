import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    
    # Map 'ent' to state names for clarity, though we can work with codes directly
    # We need to filter where 'vlh04' (Feel safe at home?) is 1 (Very safe)
    # Then group by 'ent' (State) and calculate mean of 'edad' (Age Interviewed)
    
    # Merge portad and vlh on 'folio'
    merged = df_portad.merge(df_vlh, on='folio')
    
    # Filter for 'Very safe' (value 1) in vlh04
    # Note: The sample shows vlh04 values like 2.0, 3.0, etc.
    # Metadata says: 1: Very safe, 2: Safe, 3: Unsafe, 4: Very unsafe
    safe_mask = merged['vlh04'] == 1.0
    
    filtered_df = merged[safe_mask]
    
    if filtered_df.empty:
        return pd.DataFrame({"average_age": []})
    
    # Group by 'ent' and calculate mean of 'edad'
    result = filtered_df.groupby('ent')['edad'].mean().reset_index()
    result.columns = ['State', 'average_age']
    
    return result