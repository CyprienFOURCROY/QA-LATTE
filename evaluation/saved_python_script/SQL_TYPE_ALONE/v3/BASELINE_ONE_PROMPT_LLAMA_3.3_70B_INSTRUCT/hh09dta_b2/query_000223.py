import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_su = tables["ii_su"]

    # Filter households that produce/sell dairy food and use a plot/land for showing/farming/vegetable
    df_in_filtered = df_in[df_in['inr02a'] == 1]
    df_su_filtered = df_su[df_su['su01'] == 1]

    # Merge the filtered dataframes on 'folio'
    df_merged = pd.merge(df_in_filtered, df_su_filtered, on='folio')

    # Merge the merged dataframe with 'ii_portad' on 'folio'
    df_final = pd.merge(df_merged, df_portad, on='folio')

    # Group by 'ent' (State) and calculate the average 'edad' (Age Interviewed) and count of households
    df_grouped = df_final.groupby('ent')[['edad']].mean().reset_index()
    df_grouped['count'] = df_final.groupby('ent')['edad'].count().values

    # Filter out states with 0 households
    df_grouped = df_grouped[df_grouped['count'] > 0]

    # Sort the dataframe by average 'edad' in descending order
    df_grouped = df_grouped.sort_values(by='edad', ascending=False)

    # Rename the columns
    df_grouped = df_grouped.rename(columns={'edad': 'average_age', 'ent': 'state', 'count': 'number_of_households'})

    return df_grouped