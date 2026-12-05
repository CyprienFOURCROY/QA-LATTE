import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_ah = tables["ii_ah"]
    
    # Merge all tables on folio
    df = df_portad.merge(df_inr, on='folio', how='inner')
    df = df.merge(df_ah, on='folio', how='inner')
    
    # Filter for households where:
    # - Last 12 months HHM produce/sell egg is Yes (inr02d == 1)
    # - HHM owns poultry? is Yes (ah03m == 1)
    df_filtered = df[(df['inr02d'] == 1) & (df['ah03m'] == 1)]
    
    # Replace NaN with 0 before calculating max (missing values count as 0)
    df_filtered['inr04d'] = df_filtered['inr04d'].fillna(0)
    
    # Group by state (ent) and calculate max of inr04d (Last month quantity sold: eggs)
    df_grouped = df_filtered.groupby('ent')['inr04d'].max()
    
    # Sort by max value descending and take top 5
    df_top5 = df_grouped.sort_values(ascending=False).head(5)
    
    # Reset index to make ent a column
    df_top5 = df_top5.reset_index()
    
    # Rename columns
    df_top5 = df_top5.rename(columns={'ent': 'State', 'inr04d': 'max_last_month_eggs_sold'})
    
    return df_top5