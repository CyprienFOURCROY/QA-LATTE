import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    
    # Filter households where 'rel' (Result Interview) is 20
    filtered_df = df_portad[df_portad['rel'] == 20]
    
    # Group by 'ent' (State) and calculate the mean of 'edad' (Age Interviewed)
    grouped = filtered_df.groupby('ent')['edad'].mean().reset_index()
    
    # Rename columns for clarity
    grouped.columns = ['State', 'Average_Age']
    
    # Sort by Average_Age in descending order
    grouped = grouped.sort_values(by='Average_Age', ascending=False)
    
    return grouped