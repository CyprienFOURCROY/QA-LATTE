import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_inr = tables["ii_inr"]
    df_se = tables["ii_se"]
    df_nna = tables["ii_nna"]

    # Filter households where "HHM owns/shares non-ag business" is "Yes" (nna01 == 1)
    # Note: The schema says nna01 is float32, and sample shows 2.0 and 1.0.
    # Metadata says 1: Yes, 2: No.
    mask_nna = df_nna['nna01'] == 1.0
    df_filtered = df_nna[mask_nna].copy()

    # Merge with ii_in to get the income data
    # We need to join on 'folio'
    df_merged = df_filtered.merge(df_in, on='folio', how='inner')

    # Calculate total "Amount received directly Other Government Program"
    # This corresponds to column 'in02a10' based on metadata:
    # "Column "in02a10" means: Amount received directly Other Government Program."
    # Missing values count as 0.
    df_merged['total_other_gov'] = df_merged['in02a10'].fillna(0)

    # Calculate the average "Amount received directly Other Government Program" over all households
    # ignoring missing values.
    # We need to calculate this average over the ENTIRE dataset (all households), not just the filtered ones.
    # The instruction says: "greater than the average ... over all households (ignoring missing values)"
    # So we calculate the global average first.
    
    # Get the global average from the full ii_in table
    global_avg = df_in['in02a10'].dropna().mean()

    # Filter the merged dataframe for households with total > global_avg
    df_final = df_merged[df_merged['total_other_gov'] > global_avg]

    # Sort by total_other_gov descending to get the highest ones
    df_final = df_final.sort_values(by='total_other_gov', ascending=False)

    # Select top 10
    top_10 = df_final.head(10)

    # Return all recorded information for these households
    # The question asks for "all their recorded information".
    # We should return the columns from the original tables that are relevant or all columns from the merged result?
    # Usually, in such benchmarks, returning the columns from the tables involved is expected.
    # Let's return all columns from the merged dataframe for the top 10.
    
    return top_10