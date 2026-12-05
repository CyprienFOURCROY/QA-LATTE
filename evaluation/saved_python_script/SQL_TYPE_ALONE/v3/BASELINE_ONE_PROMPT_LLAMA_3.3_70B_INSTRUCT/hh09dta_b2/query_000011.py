import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_ah = tables["ii_ah"]

    # Merge the dataframes
    df = pd.merge(df_portad, df_inr, on='folio')
    df = pd.merge(df, df_ah, on=['folio', 'ls'])

    # Filter the households whose "Last 12 months HHM produce/sell dairy food" is "Yes"
    df = df[df['inr02a'] == 1.0]

    # Group by "State" and calculate the average "Age Interviewed" and the maximum "Value living house"
    df_grouped = df.groupby('ent').agg({
        'edad': 'mean',
        'ah04a_2': 'max'
    }).reset_index()

    # Filter the groups with at least 10 households and with the maximum "Value living house" greater than 500000
    df_filtered = df_grouped[(df_grouped['edad'].count() >= 10) & (df_grouped['ah04a_2'] > 500000)]

    # Filter the groups with the average "Age Interviewed" greater than 35
    df_filtered = df_filtered[df_filtered['edad'] > 35]

    # Get the top 5 groups with the highest average "Age Interviewed"
    df_top5 = df_filtered.nlargest(5, 'edad')

    # Return the result
    return df_top5[['ent', 'edad', 'ah04a_2', 'edad'].count().reset_index(name='count')]