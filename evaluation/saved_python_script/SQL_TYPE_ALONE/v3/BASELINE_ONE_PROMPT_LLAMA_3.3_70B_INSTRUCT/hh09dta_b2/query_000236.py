import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_in = tables["ii_inr"]
    df_vlh = tables["ii_vlh"]
    df_portad = tables["ii_portad"]

    # Filter households whose "Last 12 months HHM produce/sell dairy food" is "Yes"
    df_in_filtered = df_in[df_in['inr02a'] == 1.0]

    # Merge the filtered dataframe with the vlh dataframe
    df_merged = pd.merge(df_in_filtered, df_vlh, on='folio')

    # Merge the merged dataframe with the portad dataframe
    df_merged = pd.merge(df_merged, df_portad, on='folio')

    # Group the merged dataframe by "State" and calculate the average "Total times entered rob house/business/parcel since 2005"
    df_grouped = df_merged.groupby('ent')['vlh18a'].apply(lambda x: x.dropna().mean()).reset_index()

    # Rename the columns
    df_grouped = df_grouped.rename(columns={'ent': 'State', 'vlh18a': 'Average'})

    # Filter the grouped dataframe to include only states with at least 15 households
    df_grouped = df_grouped.merge(df_merged['ent'].value_counts().reset_index(), on='State', how='inner')
    df_grouped = df_grouped[df_grouped['ent'] >= 15]
    df_grouped = df_grouped[['State', 'Average']]

    # Sort the grouped dataframe by the average in descending order and select the top 5 states
    df_result = df_grouped.sort_values(by='Average', ascending=False).head(5)

    # Count the number of households for each state
    df_counts = df_merged.groupby('ent').size().reset_index(name='Count')
    df_result = df_result.merge(df_counts, on='State', how='inner')

    # Rename the columns
    df_result = df_result.rename(columns={'State': 'State', 'Average': 'Average', 'Count': 'Count'})

    return df_result