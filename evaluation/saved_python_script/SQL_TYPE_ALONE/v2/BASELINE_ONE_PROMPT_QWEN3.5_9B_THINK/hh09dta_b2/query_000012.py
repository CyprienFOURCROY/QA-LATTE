import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_ah = tables["ii_ah"]
    
    # Calculate average "Value wash machine/stove" for households where:
    # "HHM owns/shares non-ag business" is "No" (nna01 == 2)
    # AND "State" is "Oaxaca" (ent == 20)
    # Ignoring missing values
    
    # Merge tables to get all required columns for average calculation
    merged_avg = df_ah.merge(df_nna, on='folio', how='inner')
    merged_avg = merged_avg.merge(df_portad, on='folio', how='inner')
    
    # Filter for nna01 == 2 and ent == 20
    avg_df = merged_avg[(merged_avg['nna01'] == 2) & (merged_avg['ent'] == 20)]
    
    # Calculate average of ah04f_2, ignoring NaN
    avg_value = avg_df['ah04f_2'].mean()
    
    # Now select target households:
    # "HHM owns wash machine/stove?" is "Yes" (ah03f == 1)
    # "HHM owns/shares non-ag business" is "Yes" (nna01 == 1)
    # "State" is "Oaxaca" (ent == 20)
    # "Value wash machine/stove" > average
    
    merged_target = df_ah.merge(df_nna, on='folio', how='inner')
    merged_target = merged_target.merge(df_portad, on='folio', how='inner')
    
    # Filter for target conditions
    target_df = merged_target[
        (merged_target['ah03f'] == 1) & 
        (merged_target['nna01'] == 1) & 
        (merged_target['ent'] == 20) & 
        (merged_target['ah04f_2'] > avg_value)
    ]
    
    # Sort by ah04f_2 descending and take top 50
    result = target_df.sort_values('ah04f_2', ascending=False).head(50)
    
    # Select required columns
    result = result[['folio', 'ah04f_2']]
    
    return result