import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_se = tables["ii_se"]

    # Merge the dataframes on 'folio'
    df = pd.merge(df_portad, df_su, on='folio')
    df = pd.merge(df, df_se, on='folio')

    # Filter the data
    df_filtered = df[(df['su01'] == 1) & (df['se01d'] == 1)]

    # Group by 'ent' and calculate the average 'edad' and count of households
    df_grouped = df_filtered.groupby('ent')[['edad']].mean().reset_index()
    df_grouped['count'] = df_filtered.groupby('ent').size().values

    # Calculate the overall average 'edad'
    overall_avg_edad = df_filtered['edad'].mean()

    # Filter the grouped data to include only those with average 'edad' greater than the overall average
    df_result = df_grouped[df_grouped['edad'] > overall_avg_edad]

    # Sort the result by 'edad' in descending order
    df_result = df_result.sort_values(by='edad', ascending=False)

    return df_result