import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Extract tables from the dictionary
    df_nna = tables["ii_nna"]
    df_in = tables["ii_in"]
    
    # Filter households where "HHM owns/shares non-ag business" is "Yes" (value 1)
    # nna01: 1 = Yes
    business_owners_folios = df_nna[df_nna['nna01'] == 1]['folio'].unique()
    
    # Filter income data for these specific households
    # We need to ensure we only process rows belonging to these households
    df_filtered_in = df_in[df_in['folio'].isin(business_owners_folios)].copy()
    
    # Handle missing values: count as 0
    # We fill NaN with 0 for the target column 'in02a10'
    df_filtered_in['in02a10'] = df_filtered_in['in02a10'].fillna(0)
    
    # Group by State (ent)
    # Calculate total amount received directly Other Government Program (in02a10)
    # Calculate the number of households (count of folios)
    result = df_filtered_in.groupby('ent').agg(
        total_other_gov_program=('in02a10', 'sum'),
        num_households=('folio', 'count')
    ).reset_index()
    
    # Filter: Only include those with total amount >= 10000
    result = result[result['total_other_gov_program'] >= 10000]
    
    # Sort: From highest to lowest total amount
    result = result.sort_values(by='total_other_gov_program', ascending=False)
    
    return result