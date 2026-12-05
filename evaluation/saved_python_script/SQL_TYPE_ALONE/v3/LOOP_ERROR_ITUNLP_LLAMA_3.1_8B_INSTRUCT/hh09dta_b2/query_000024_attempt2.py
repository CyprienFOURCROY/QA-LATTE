import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    
    # Merge the two tables on 'folio'
    merged_df = pd.merge(df_portad, df_ah, on='folio')
    
    # Filter out missing values in 'vlh18a'
    merged_df = merged_df[merged_df['vlh18a'].notna()]
    
    # Filter out missing values in 'vlh18a' in 'ii_ah' table
    merged_df = merged_df[merged_df['ah04n_2'].notna()]
    
    # Group by 'ent' and calculate the average of 'vlh18a'
    avg_df = merged_df.groupby('ent')['vlh18a'].mean().reset_index()
    
    # Sort the average values in descending order
    avg_df = avg_df.sort_values(by='vlh18a', ascending=False)
    
    # Select the top 5 values
    top_5_df = avg_df.head(5)
    
    return top_5_df