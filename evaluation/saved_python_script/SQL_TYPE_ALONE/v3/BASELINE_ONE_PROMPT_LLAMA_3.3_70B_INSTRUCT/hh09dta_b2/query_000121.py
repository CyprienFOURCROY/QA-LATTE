import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]

    # Merge the dataframes
    df = pd.merge(df_portad, df_ah, on=['folio', 'ls'])
    df = pd.merge(df, df_crh, on='folio')

    # Filter the data
    df = df[(df['ah03d'] == 1) & (df['crh02_1'] == 1)]

    # Group by 'ent' and calculate the average 'crh02_2'
    df_grouped = df.groupby('ent')['crh02_2'].mean().reset_index()

    # Filter the data where the average 'crh02_2' is greater than 5000
    df_filtered = df_grouped[df_grouped['crh02_2'] > 5000]

    # Sort the data in descending order and get the top 5
    df_sorted = df_filtered.sort_values(by='crh02_2', ascending=False).head(5)

    return df_sorted