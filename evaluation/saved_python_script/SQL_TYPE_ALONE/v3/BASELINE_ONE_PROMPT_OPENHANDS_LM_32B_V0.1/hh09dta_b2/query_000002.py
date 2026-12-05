import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_vlh = tables["ii_vlh"]
    
    # Filter households where someone knows a family/friend who has been robbed in the last 5 years
    filtered_df = df_vlh[df_vlh['vlh08a'] == 1]
    
    # Calculate the average age in which they arrived in the house
    avg_arrival_age = filtered_df['vlh03'].mean()
    
    # Filter households where they feel unsafe or very unsafe at home
    unsafe_households = df_vlh[(df_vlh['vlh04'] == 3) | (df_vlh['vlh04'] == 4)]
    
    # Further filter those where the age in which they arrived in the house is less than the average
    result_df = unsafe_households[unsafe_households['vlh03'] < avg_arrival_age]
    
    # Select the required columns
    result_df = result_df[['folio', 'vlh04', 'vlh03']]
    
    # Rename columns for clarity
    result_df.columns = ['Household ID', 'Feel safe at home?', 'Age in which he arrived in house?']
    
    return result_df