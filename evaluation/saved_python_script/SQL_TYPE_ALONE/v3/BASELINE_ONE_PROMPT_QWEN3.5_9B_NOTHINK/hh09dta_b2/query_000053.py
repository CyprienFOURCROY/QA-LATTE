import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_in = tables["ii_in"]
    
    # Filter households where Age Interviewed > 40
    # Note: 'edad' is float32, so we compare directly.
    filtered_portad = df_portad[df_portad['edad'] > 40]
    
    # Get the folios from the filtered households
    folios_over_40 = filtered_portad['folio'].unique()
    
    # Filter vlh for "Feel safe at home?" (vlh04) is "Unsafe" (value 3)
    # vlh04 values: 1: Very safe, 2: Safe, 3: Unsafe, 4: Very unsafe
    unsafe_vlh = df_vlh[df_vlh['vlh04'] == 3]
    folios_unsafe = unsafe_vlh['folio'].unique()
    
    # Intersection: Households > 40 AND feel unsafe at home
    target_folios = np.intersect1d(folios_over_40, folios_unsafe)
    
    if len(target_folios) == 0:
        return pd.DataFrame({"average_amount": [np.nan]})
    
    # Filter in table for these folios
    target_in = df_in[df_in['folio'].isin(target_folios)]
    
    # Filter for "Amount received directly Other Government Program" (in02a10) > 0
    # Note: in02a10 is float32. We need to handle potential NaNs.
    # The condition is strictly greater than 0.
    valid_in = target_in[target_in['in02a10'] > 0]
    
    if len(valid_in) == 0:
        return pd.DataFrame({"average_amount": [np.nan]})
    
    # Calculate the average
    avg_amount = valid_in['in02a10'].mean()
    
    return pd.DataFrame({"average_amount": [avg_amount]})