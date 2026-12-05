import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]
    df_inr = tables["ii_inr"]

    # Filter households where "HHM owns living house?" is "Yes" (1)
    # and "Last 12 months HHM produce/sell dairy food" is "Yes" (1)
    # and "Value living house" is not missing.
    
    # Start with the full dataset joined on folio
    # We need to check conditions across tables.
    # Condition 1: df_ah['ah03a'] == 1.0 (HHM owns living house?)
    # Condition 2: df_inr['inr02a'] == 1.0 (Last 12 months HHM produce/sell dairy food)
    # Condition 3: df_ah['ah04a_2'] is not NaN (Value living house exists)
    
    # First, identify the set of households that satisfy conditions 1 and 2
    # and have a non-null value for 'ah04a_2'.
    
    # Merge ah and inr on folio
    merged = df_ah.merge(df_inr, on='folio', how='inner')
    
    # Filter for 'ah03a' == 1 and 'inr02a' == 1
    filtered = merged[(merged['ah03a'] == 1.0) & (merged['inr02a'] == 1.0)]
    
    # Filter for non-null 'ah04a_2'
    filtered = filtered[filtered['ah04a_2'].notna()]
    
    # Calculate the average of 'ah04a_2' for this filtered set
    avg_value = filtered['ah04a_2'].mean()
    
    # Now filter the original filtered set to keep only those where 'ah04a_2' >= avg_value
    final_result = filtered[filtered['ah04a_2'] >= avg_value]
    
    # Select required columns: Household ID (folio), HHM owns living house? (ah03a), Value living house (ah04a_2)
    result_df = final_result[['folio', 'ah03a', 'ah04a_2']]
    
    return result_df