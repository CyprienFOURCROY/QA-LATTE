import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_inr = tables["ii_inr"]
    df_vlh = tables["ii_vlh"]
    df_portad = tables["ii_portad"]

    # Merge the dataframes on 'folio'
    merged_df = pd.merge(df_inr, df_vlh, on='folio')
    merged_df = pd.merge(merged_df, df_portad, on='folio')

    # Filter the dataframe based on the conditions
    filtered_df = merged_df[(merged_df['inr05a_1'] == 1) & (merged_df['vlh08a'] == 1)]

    # Group the dataframe by 'ent' and calculate the average 'edad'
    grouped_df = filtered_df.groupby('ent')['edad'].agg(['mean', 'count']).reset_index()

    # Filter the groups with at least 2 households
    filtered_groups = grouped_df[grouped_df['count'] >= 2]

    # Sort the groups by the average 'edad' in descending order and select the top 5
    top_groups = filtered_groups.sort_values(by='mean', ascending=False).head(5)

    return top_groups[['ent', 'mean', 'count']]