import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # Merge the two dataframes on 'folio'
    df_merged = pd.merge(df_portad, df_vlh, on='folio')

    # Filter the dataframe to include only households where the answer to "Feel safe at home?" is "Very safe" or "Safe"
    df_filtered = df_merged[(df_merged['vlh04'] == 1) | (df_merged['vlh04'] == 2)]

    # Group the dataframe by 'ent' and calculate the average 'edad' and count of households for each group
    df_grouped = df_filtered.groupby('ent').agg({'edad': ['mean', 'count']})

    # Rename the columns
    df_grouped.columns = ['average_age', 'count']

    # Filter the dataframe to include only groups with at least 3 households
    df_filtered_groups = df_grouped[df_grouped['count'] >= 3]

    # Sort the dataframe by 'average_age' in descending order and select the top 5 groups
    df_top_groups = df_filtered_groups.sort_values(by='average_age', ascending=False).head(5)

    # Reset the index to include 'ent' in the dataframe
    df_top_groups = df_top_groups.reset_index()

    return df_top_groups