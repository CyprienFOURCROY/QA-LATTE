import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_se = tables["ii_se"]
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]

    # Merge the dataframes
    df = pd.merge(df_se, df_ah, on='folio')
    df = pd.merge(df, df_portad, on='folio')

    # Filter the data
    df = df[(df['se05_1a'] == 1) & (df['ah04e_1'] == 1)]

    # Group by 'ent' and calculate the average 'ah04e_2'
    df_grouped = df.groupby('ent')['ah04e_2'].mean().reset_index()

    # Calculate the overall average 'ah04e_2'
    overall_avg = df['ah04e_2'].mean()

    # Filter the groups with average 'ah04e_2' greater than the overall average
    df_filtered = df_grouped[df_grouped['ah04e_2'] > overall_avg]

    # Sort the result by 'ah04e_2' in descending order
    df_sorted = df_filtered.sort_values(by='ah04e_2', ascending=False)

    return df_sorted