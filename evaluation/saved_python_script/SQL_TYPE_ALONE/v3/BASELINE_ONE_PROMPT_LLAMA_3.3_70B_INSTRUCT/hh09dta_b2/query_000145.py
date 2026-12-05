import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_crh = tables["ii_crh"]

    # Merge the dataframes on 'folio'
    merged_df = pd.merge(df_portad, df_vlh, on='folio')
    merged_df = pd.merge(merged_df, df_crh, on='folio')

    # Filter the dataframe based on the conditions
    filtered_df = merged_df[(merged_df['vlh04'] <= 2) & (merged_df['crh02_1'] == 1)]

    # Group the dataframe by 'ent' and calculate the average 'edad' and count of households
    grouped_df = filtered_df.groupby('ent')[['edad']].mean().reset_index()
    grouped_df['count'] = filtered_df.groupby('ent')['edad'].count().values

    # Sort the dataframe by 'edad' in descending order
    sorted_df = grouped_df.sort_values(by='edad', ascending=False)

    return sorted_df