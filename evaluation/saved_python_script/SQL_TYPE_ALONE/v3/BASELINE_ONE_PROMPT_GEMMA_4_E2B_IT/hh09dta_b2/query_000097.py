import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_in = tables["ii_in_enriched"]

    # Step 1: Calculate the average "Amount received directly Other Government Program" for households where "Last 12 months received Liconsa Milk?" is "No" (in03a == 3), ignoring missing values.
    
    # Filter for 'No' (in03a == 3)
    df_no_liconsa = df_in[df_in['in03a'] == 3].copy()
    
    # Calculate the average of 'in02a10', ignoring NaNs
    avg_other_gov_program_no_liconsa = df_no_liconsa['in02a10'].mean()

    # Step 2 & 3: Identify households where "Last 12 months received Liconsa Milk?" is "Yes" (in03a == 1) 
    # and whose "Amount received directly Other Government Program" (in02a10) is greater than the calculated average.
    
    df_yes_liconsa = df_in[df_in['in03a'] == 1].copy()
    
    # Filter based on the condition
    df_filtered = df_yes_liconsa[df_yes_liconsa['in02a10'] > avg_other_gov_program_no_liconsa]

    # Step 4: Select the top 5 households based on the highest "Amount received directly Other Government Program".
    
    # Sort by 'in02a10' descending and take the top 5
    df_result = df_filtered.sort_values(by='in02a10', ascending=False).head(5)

    # Step 5: Format the output.
    
    # Select required columns: Household ID (folio) and Amount received directly Other Government Program (in02a10)
    result = df_result[['folio', 'in02a10']]
    
    return result