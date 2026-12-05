import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]

    # Merge the two dataframes on 'folio'
    df_merged = pd.merge(df_portad, df_ah, on='folio')

    # Filter the dataframe for households where 'HHM owns motor vehicle?' is 'Yes'
    df_filtered = df_merged[df_merged['ah03d'] == 1.0]

    # Group the dataframe by 'State' and calculate the average 'Age Interviewed' and count of households
    df_grouped = df_filtered.groupby('ent')[['edad']].mean().reset_index()
    df_grouped['count'] = df_filtered.groupby('ent')['edad'].count().values

    # Sort the dataframe by average 'Age Interviewed' in descending order and select the top 5
    df_sorted = df_grouped.sort_values(by='edad', ascending=False).head(5)

    # Rename the columns
    df_sorted = df_sorted.rename(columns={'ent': 'State', 'edad': 'Average Age Interviewed'})

    return df_sorted