import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    
    # Filter out missing values in 'vlh18a'
    df_ah = df_ah[df_ah['vlh18a'].notna()]
    
    # Filter out missing values in 'ah04n_2'
    df_ah = df_ah[df_ah['ah04n_2'].notna()]
    
    # Group by 'ent' and calculate the average of 'vlh18a'
    avg_df = df_ah.groupby('ent')['vlh18a'].mean().reset_index()
    
    # Sort the average values in descending order
    avg_df = avg_df.sort_values(by='vlh18a', ascending=False)
    
    # Select the top 5 values
    top_5_df = avg_df.head(5)
    
    return top_5_df