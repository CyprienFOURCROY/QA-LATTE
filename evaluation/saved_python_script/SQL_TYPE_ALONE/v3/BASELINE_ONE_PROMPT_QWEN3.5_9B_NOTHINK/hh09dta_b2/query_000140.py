import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_in = tables["ii_in"]
    df_nna = tables["ii_nna"]

    # Filter households where "HHM owns/shares non-ag business" is "Yes" (nna01 == 1)
    # Note: The question asks for the average across households.
    # The metric to average is "the household's number of interviewed persons..."
    # This implies we need to count the number of persons (rows in portad) per household
    # that satisfy the condition "Feel safe at home?" is "Very safe" AND the household condition.
    
    # Step 1: Identify households where nna01 == 1
    households_with_business = df_nna[df_nna['nna01'] == 1]['folio'].unique()
    
    # Step 2: Filter individuals in portad who feel safe at home (vlh04 == 1)
    # We need to join portad with vlh to get vlh04
    df_merged = df_portad.merge(df_vlh, on='folio', how='inner')
    
    # Filter for individuals who feel safe at home (vlh04 == 1)
    # And whose household has a non-ag business (folio in households_with_business)
    df_filtered = df_merged[
        (df_merged['vlh04'] == 1) & 
        (df_merged['folio'].isin(households_with_business))
    ]
    
    # Step 3: Calculate the number of interviewed persons per household that meet the criteria
    # Group by folio and count the number of rows (persons)
    counts_per_household = df_filtered.groupby('folio').size().reset_index(name='count_persons')
    
    # Step 4: Calculate the average of these counts
    if len(counts_per_household) == 0:
        avg_count = 0.0
    else:
        avg_count = counts_per_household['count_persons'].mean()
    
    return pd.DataFrame({"average_count": [avg_count]})