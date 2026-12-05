import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]

    # Merge the dataframes
    df = pd.merge(df_portad, df_crh, on='folio')
    df = pd.merge(df, df_vlh, on='folio')

    # Filter the data
    df = df[(df['vlh04'] == 1) | (df['vlh04'] == 2)]
    df = df[df['crh02_1'] == 1]

    # Group by 'ent' and calculate the average 'crh04_2'
    df_avg = df.groupby('ent')['crh04_2'].mean().reset_index()

    # Sort the data and get the top 5
    df_avg = df_avg.sort_values(by='crh04_2', ascending=False).head(5)

    return df_avg