import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]
    df_portad = tables["ii_portad"]

    # Merge the dataframes on 'folio'
    merged_df = pd.merge(df_crh, df_vlh, on='folio')
    merged_df = pd.merge(merged_df, df_portad, on='folio')

    # Filter the dataframe based on the conditions
    filtered_df = merged_df[(merged_df['crh02_1'] == 1) & (~merged_df['vlh04'].isin([1]))]

    # Group the dataframe by 'ent' and 'vlh04', and calculate the average 'crh02_2' and 'edad'
    grouped_df = filtered_df.groupby(['ent', 'vlh04']).agg({'crh02_2': lambda x: x.fillna(0).mean(), 'edad': 'mean', 'folio': 'count'})

    # Sort the dataframe by the average 'crh02_2' in descending order and get the top 10 combinations
    top_10_combinations = grouped_df.sort_values(by='crh02_2', ascending=False).head(10)

    # Reset the index to get the 'ent' and 'vlh04' as columns
    top_10_combinations = top_10_combinations.reset_index()

    # Rename the columns
    top_10_combinations = top_10_combinations.rename(columns={'crh02_2': 'average_crh02_2', 'edad': 'average_edad', 'folio': 'count'})

    return top_10_combinations