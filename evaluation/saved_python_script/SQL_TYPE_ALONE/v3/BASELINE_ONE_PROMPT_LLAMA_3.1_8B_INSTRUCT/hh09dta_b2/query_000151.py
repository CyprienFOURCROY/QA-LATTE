import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    
    # Filter the data to only include rows where 'State' is not missing
    df_portad = df_portad.dropna(subset=['ent'])
    
    # Group the data by 'State' and count the number of households
    household_counts = df_portad.groupby('ent')['folio'].count().reset_index()
    
    # Merge the household counts with the 'ii_in' table to get the average 'Total times entered rob house/business/parcel since 2005'
    merged_df = pd.merge(household_counts, df_in, on='folio')
    
    # Filter the data to only include rows where 'Total times entered rob house/business/parcel since 2005' is not missing
    merged_df = merged_df.dropna(subset=['vlh18a'])
    
    # Group the data by 'State' and calculate the average 'Total times entered rob house/business/parcel since 2005'
    averages = merged_df.groupby('ent')['vlh18a'].mean().reset_index()
    
    # Filter the data to only include rows where the number of households is at least 5
    averages = averages[averages['folio'] >= 5]
    
    # Sort the data by the average 'Total times entered rob house/business/parcel since 2005' in descending order
    averages = averages.sort_values(by='vlh18a', ascending=False)
    
    return averages