import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Merge the two dataframes on 'folio' and 'ls'
    df_merged = pd.merge(df_portad, df_ah, on=['folio', 'ls'])

    # Filter the dataframe to include only households where the answer to "Feel safe at home?" is "Very safe" or "Safe"
    df_filtered = df_merged[(df_merged['vlh04'] == 1) | (df_merged['vlh04'] == 2)]

    # Group the dataframe by 'ent' and calculate the average 'ah04e_2'
    df_grouped = df_filtered.groupby('ent')['ah04e_2'].mean().reset_index()

    # Sort the dataframe by 'ah04e_2' in descending order and select the top 10
    df_sorted = df_grouped.sort_values(by='ah04e_2', ascending=False).head(10)

    return df_sorted