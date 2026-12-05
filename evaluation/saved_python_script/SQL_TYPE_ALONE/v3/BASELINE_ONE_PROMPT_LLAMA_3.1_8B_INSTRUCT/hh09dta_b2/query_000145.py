import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    
    # Filter households for which the answer to "Feel safe at home?" is "Very safe" or "Safe" 
    # and whose "Last 12 months money owed credit/loans" is "Value"
    filtered_df = df_vlh[(df_vlh['vlh04'] == 1) | (df_vlh['vlh04'] == 2) & (df_vlh['crh02_1'] == 1)]
    
    # Merge the filtered households with the ii_portad table
    merged_df = pd.merge(filtered_df, df_portad, on='folio')
    
    # Group the merged DataFrame by "State" and calculate the average "Age Interviewed" and count
    grouped_df = merged_df.groupby('ent')[['edad']].mean().reset_index()
    grouped_df['count'] = merged_df.groupby('ent')['folio'].count()
    
    # Sort the grouped DataFrame by the average "Age Interviewed" in descending order
    sorted_df = grouped_df.sort_values(by='edad', ascending=False)
    
    return sorted_df