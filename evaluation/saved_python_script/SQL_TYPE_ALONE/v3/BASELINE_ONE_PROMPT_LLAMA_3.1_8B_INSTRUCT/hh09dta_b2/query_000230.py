import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households for which the answer to "HHM owns motor vehicle?" is "Yes" 
    # and whose "Amount received directly Other Government Program" is greater than 0
    filtered_df = df_in[(df_in['in01a10_1'] == 1) & (df_in['in02a10'] > 0)]

    # Merge with ii_portad to get "Age Interviewed"
    merged_df = pd.merge(filtered_df, df_portad, on='folio')

    # Group by "State" and calculate average "Age Interviewed" and total "Amount received directly Other Government Program"
    grouped_df = merged_df.groupby('ent').agg({
        'edad': 'mean',
        'in02a10': 'sum'
    }).reset_index()

    # Sort by average "Age Interviewed" in descending order and select top 5
    sorted_df = grouped_df.sort_values(by='edad', ascending=False).head(5)

    return sorted_df