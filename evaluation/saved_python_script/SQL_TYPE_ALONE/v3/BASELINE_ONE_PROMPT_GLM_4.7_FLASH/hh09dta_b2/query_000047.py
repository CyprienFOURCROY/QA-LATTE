import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Extract the necessary tables
    df_vlh = tables["ii_vlh"]
    df_portad = tables["ii_portad"]
    
    # Merge the tables on 'folio' to get State and Age into the vlh dataframe
    merged_df = df_vlh.merge(df_portad, on='folio', how='left')
    
    # Calculate the average 'Total times entered rob house/business/parcel' (vlh18)
    # for households in Oaxaca (ent == 20.0), ignoring missing values
    oaxaca_mask = merged_df['ent'] == 20.0
    valid_vlh18_mask = merged_df['vlh18'].notna()
    average_vlh18 = merged_df.loc[oaxaca_mask & valid_vlh18_mask, 'vlh18'].mean()
    
    # Filter households where vlh18 is greater than the calculated average
    # and vlh18 is not missing
    result_mask = (merged_df['vlh18'] > average_vlh18) & (merged_df['vlh18'].notna())
    
    # Select the required columns
    result = merged_df.loc[result_mask, ['folio', 'ent', 'edad', 'vlh18', 'vlh04']]
    
    return result