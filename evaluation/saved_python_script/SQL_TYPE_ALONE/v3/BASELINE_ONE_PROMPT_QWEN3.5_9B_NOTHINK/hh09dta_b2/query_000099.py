import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    
    # Filter households where "Last 12 months amount received pension?" is "Value in pesos"
    # This corresponds to column 'in01e_1' having value 1
    mask = df_in['in01e_1'] == 1
    
    # Filter the income dataframe
    df_in_filtered = df_in[mask].copy()
    
    # Merge with portad to get the 'ent' (State) column
    # We need to join on 'folio'
    df_merged = df_in_filtered.merge(df_portad[['folio', 'ent']], on='folio', how='inner')
    
    # Get the pension amount column 'in01e_2'
    # Replace NaN with 0 as per instructions
    pension_amounts = df_merged['in01e_2'].fillna(0)
    
    # Group by State ('ent') and calculate the mean
    result = pension_amounts.groupby(df_merged['ent']).mean().reset_index()
    result.columns = ['ent', 'average_pension']
    
    # Sort by average_pension descending
    result = result.sort_values(by='average_pension', ascending=False).reset_index(drop=True)
    
    return result