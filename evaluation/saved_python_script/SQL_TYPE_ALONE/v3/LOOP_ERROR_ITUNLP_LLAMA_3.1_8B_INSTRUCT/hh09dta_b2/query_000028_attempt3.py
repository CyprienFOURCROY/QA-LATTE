import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]

    # Filter households for which the answer to "HHM owns motor vehicle?" is "No" and 
    # whose "Amount received directly Other Government Program" is greater than 0
    filtered_df = df_ah[(df_ah['ah03d'] == 3) & (df_in['in02a10_2'] > 0)]

    # Merge the filtered households with the portad table
    merged_df = pd.merge(filtered_df, df_portad, on=['folio', 'ls'])

    # Group the merged dataframe by "State" and calculate the average "Age Interviewed" 
    # and the number of households for each group
    grouped_df = merged_df.groupby('ent')['edad'].mean().reset_index()
    grouped_df['count'] = merged_df.groupby('ent').size()

    # Find the minimum count across all groups
    min_count = grouped_df['count'].min()

    # Filter the grouped dataframe to include only groups with at least the minimum count
    filtered_grouped_df = grouped_df[grouped_df['count'] >= min_count]

    # Sort the filtered grouped dataframe by the average "Age Interviewed" in descending order
    sorted_df = filtered_grouped_df.sort_values(by='edad', ascending=False)

    # Select the top 5 rows
    top_5_df = sorted_df.nlargest(5, 'edad')

    # Calculate the average age for each state
    top_5_df['average_age'] = top_5_df['edad'] / top_5_df['count']

    # Select the required columns
    result_df = top_5_df[['ent', 'average_age', 'count']]

    return result_df