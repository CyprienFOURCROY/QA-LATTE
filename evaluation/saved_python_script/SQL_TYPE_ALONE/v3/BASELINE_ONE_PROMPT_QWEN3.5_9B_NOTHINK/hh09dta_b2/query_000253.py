import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_in = tables["ii_in"]

    # Filter for Oaxaca (ent == 20)
    # Filter for "Last 12 months money owed credit/loans" is "Value" (crh02_1 == 1.0)
    # Filter for "Last 12 months received Liconsa Milk?" is "No" (in03a == 3.0)
    
    # We need to join on 'folio'
    # First, create a boolean mask for the conditions
    
    # Condition 1: State is Oaxaca (ent == 20)
    mask_state = df_portad['ent'] == 20.0
    
    # Condition 2: Last 12 months money owed credit/loans is "Value" (crh02_1 == 1.0)
    mask_credit_value = df_crh['crh02_1'] == 1.0
    
    # Condition 3: Last 12 months received Liconsa Milk? is "No" (in03a == 3.0)
    mask_milk_no = df_in['in03a'] == 3.0
    
    # Merge the tables on 'folio'
    # We can merge sequentially or all at once. Let's merge portad and crh first, then with in.
    df_merged = df_portad.merge(df_crh, on='folio', how='inner')
    df_merged = df_merged.merge(df_in, on='folio', how='inner')
    
    # Apply the filters
    df_filtered = df_merged[mask_state & mask_credit_value & mask_milk_no]
    
    # Select the age column and sort by it ascending
    df_sorted = df_filtered.sort_values(by='edad')
    
    # Get the top 5 rows
    df_top5 = df_sorted.head(5)
    
    # Select only the 'folio' and 'edad' columns for the result
    result = df_top5[['folio', 'edad']]
    
    return result