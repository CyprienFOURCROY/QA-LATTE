import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    
    # Filter households whose "Number of times robbed in HH" is greater than 0
    df_filtered = df_vlh[df_vlh["vlh13"] > 0]
    
    # Merge with ii_portad to get "Age Interviewed"
    df_merged = pd.merge(df_filtered, df_portad, on="folio")
    
    # Group by "State" and calculate average "Age Interviewed"
    df_grouped = df_merged.groupby("ent")["edad"].mean().reset_index()
    
    # Sort by average "Age Interviewed" in descending order and get the top 5
    df_sorted = df_grouped.sort_values(by="edad", ascending=False).head(5)
    
    return df_sorted