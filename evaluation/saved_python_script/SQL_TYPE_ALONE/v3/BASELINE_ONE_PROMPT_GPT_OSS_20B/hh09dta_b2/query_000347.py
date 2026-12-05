import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]
    df_portad = tables["ii_portad"]
    
    # Merge household-level data with direct program amounts
    df_merged = df_ah.merge(df_in[['folio', 'in02a10']], on='folio', how='left')
    
    # Filter households that own a living house and received >0 from Other Government Program
    df_filtered = df_merged[(df_merged['ah03a'] == 1) & (df_merged['in02a10'] > 0)]
    
    # Compute average Value living house (ah04a_2) ignoring missing values
    avg_val = df_filtered['ah04a_2'].dropna().mean()
    
    # Select households with Value living house greater than the average
    df_result = df_merged[
        (df_merged['ah03a'] == 1) &
        (df_merged['ah04a_2'].notna()) &
        (df_merged['ah04a_2'] > avg_val)
    ]
    
    # Merge with state information
    df_result = df_result.merge(df_portad[['folio', 'ent']], on='folio', how='left')
    
    # Prepare final output
    result = df_result[['folio', 'ent', 'ah04a_2']].drop_duplicates(subset='folio')
    result = result.rename(columns={
        'folio': 'Household ID',
        'ent': 'State',
        'ah04a_2': 'Value living house'
    })
    
    return result