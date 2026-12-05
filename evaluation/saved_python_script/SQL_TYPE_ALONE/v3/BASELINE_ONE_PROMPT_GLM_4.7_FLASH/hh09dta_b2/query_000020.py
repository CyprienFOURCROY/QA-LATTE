import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Extract tables from the dictionary
    df_nna = tables["ii_nna"]
    df_in = tables["ii_in"]
    df_inr = tables["ii_inr"]
    df_se = tables["ii_se"]
    df_portad = tables["ii_portad"]

    # Calculate the average of 'in02a10' over all households (ignoring missing values)
    avg_in02a10 = df_in['in02a10'].mean()

    # Create a version of 'in02a10' where missing values are treated as 0 for comparison and sorting
    df_in['in02a10_filled'] = df_in['in02a10'].fillna(0)

    # Filter households where 'nna01' is 1 (Yes) and 'in02a10' > average
    # First, identify households that own non-ag business
    df_nna_yes = df_nna[df_nna['nna01'] == 1]
    
    # Merge to filter df_in by folios that satisfy the business condition
    df_filtered = df_in.merge(df_nna_yes, on='folio', how='inner')
    
    # Apply the income condition
    df_filtered = df_filtered[df_filtered['in02a10_filled'] > avg_in02a10]

    # Sort by 'in02a10' (descending) and select the top 10
    df_top_10 = df_filtered.sort_values('in02a10_filled', ascending=False).head(10)

    # Join all relevant tables to get all recorded information for these households
    result = df_top_10.merge(df_inr, on='folio', how='left')
    result = result.merge(df_se, on='folio', how='left')
    result = result.merge(df_portad, on='folio', how='left')

    # Clean up the temporary column used for calculation
    if 'in02a10_filled' in result.columns:
        result = result.drop(columns=['in02a10_filled'])

    return result