import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]

    # Filter households where Last 12 months HHM produce/sell dairy food is "Yes" (value 1)
    dairy_producers = df_inr[df_inr['inr02a'] == 1.0]

    # Merge with portad to get state information
    merged = pd.merge(dairy_producers, df_portad, on='folio')

    # Calculate total quantity sold: Last 12 months quantity sold dairy products
    # Missing values count as 0
    merged['total_dairy_sold'] = merged['inr03a'].fillna(0)

    # Group by state and calculate average total dairy sold
    result = merged.groupby('ent')['total_dairy_sold'].mean().reset_index()

    # Rename columns for clarity
    result.columns = ['state', 'avg_total_dairy_sold']

    return result