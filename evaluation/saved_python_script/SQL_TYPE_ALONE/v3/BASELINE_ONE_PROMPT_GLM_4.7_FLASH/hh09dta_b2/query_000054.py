import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Extract the necessary tables
    portad = tables["ii_portad"]
    income = tables["ii_in"]
    
    # Filter households where Age Interviewed > 60
    # We select folio and ent to perform the join and grouping
    filtered_portad = portad[portad['edad'] > 60][['folio', 'ent']]
    
    # Merge with income data to get the 'in02a10' column
    merged = pd.merge(filtered_portad, income, on='folio', how='inner')
    
    # Replace missing values (NaN) with 0 as per instructions
    merged['in02a10'] = merged['in02a10'].fillna(0)
    
    # Group by State and calculate the average
    result = merged.groupby('ent')['in02a10'].mean().reset_index()
    
    # Rename the resulting column for clarity
    result.columns = ['ent', 'average_in02a10']
    
    return result