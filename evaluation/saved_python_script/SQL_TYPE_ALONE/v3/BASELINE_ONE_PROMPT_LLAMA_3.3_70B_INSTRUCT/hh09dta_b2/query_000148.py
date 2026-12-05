import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_nna = tables["ii_nna"]

    # Merge the dataframes
    df = pd.merge(df_portad, df_vlh, on='folio')
    df = pd.merge(df, df_nna, on='folio')

    # Filter the data
    df_filtered = df[(df['vlh01c'] == 1) & (df['nna01'] == 1)]

    # Group by 'ent' and calculate the average 'edad'
    df_grouped = df_filtered.groupby('ent')['edad'].mean().reset_index()

    # Calculate the overall average 'edad'
    avg_edad = df_filtered['edad'].mean()

    # Filter the grouped data
    df_result = df_grouped[df_grouped['edad'] > avg_edad]

    # Sort the result
    df_result = df_result.sort_values(by='edad', ascending=False)

    return df_result