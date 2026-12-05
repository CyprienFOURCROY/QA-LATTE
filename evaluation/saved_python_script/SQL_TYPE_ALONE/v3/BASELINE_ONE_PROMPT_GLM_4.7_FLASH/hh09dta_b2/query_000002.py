import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_vlh = tables['ii_vlh']
    
    # Calculate average age for households where robbery (last 5 years) is Yes
    # Column vlh08a: 1 = Yes, 3 = No
    # Column vlh03: Age in which he arrived in house?
    # Ignore missing values: .mean() handles NaNs
    avg_age = df_vlh[df_vlh['vlh08a'] == 1]['vlh03'].mean()
    
    # Filter for households feeling unsafe
    # Column vlh04: 1 = Very safe, 2 = Safe, 3 = Unsafe, 4 = Very unsafe
    df_unsafe = df_vlh[(df_vlh['vlh04'] == 3) | (df_vlh['vlh04'] == 4)]
    
    # Filter for age less than the average age
    df_result = df_unsafe[df_unsafe['vlh03'] < avg_age]
    
    # Select required columns
    # Household ID: folio
    # Feel safe at home?: vlh04
    # Age in which he arrived in house?: vlh03
    result = df_result[['folio', 'vlh04', 'vlh03']]
    
    return result