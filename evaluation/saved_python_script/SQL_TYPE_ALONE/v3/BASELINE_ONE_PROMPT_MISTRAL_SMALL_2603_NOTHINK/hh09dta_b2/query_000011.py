import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_ah = tables["ii_ah"]

    # Filter households where dairy food is produced/sold (inr02a == 1)
    dairy_producers = df_inr[df_inr['inr02a'] == 1.0]

    # Merge with portad to get state and age information
    merged = pd.merge(dairy_producers, df_portad, on='folio')

    # Filter for valid state values (2-32)
    valid_states = [2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 16.0, 17.0, 18.0, 19.0, 20.0, 21.0, 22.0, 25.0, 26.0, 28.0, 29.0, 30.0, 31.0, 32.0]
    merged = merged[merged['ent'].isin(valid_states)]

    # Merge with ah to get value of living house
    merged = pd.merge(merged, df_ah, on=['folio', 'ls'])

    # Filter for valid value of living house (ah04a_2 > 500000)
    merged = merged[merged['ah04a_2'] > 500000]

    # Group by state and calculate required metrics
    grouped = merged.groupby('ent').agg(
        count=('ent', 'size'),
        avg_age=('edad', 'mean'),
        max_value=('ah04a_2', 'max')
    ).reset_index()

    # Filter groups with at least 10 households
    grouped = grouped[grouped['count'] >= 10]

    # Sort by average age descending and take top 5
    grouped = grouped.sort_values('avg_age', ascending=False).head(5)

    # Filter original data for these states
    result_states = grouped['ent'].tolist()
    final_data = merged[merged['ent'].isin(result_states)]

    # Group again to get final metrics
    final_grouped = final_data.groupby('ent').agg(
        avg_age=('edad', 'mean'),
        max_value=('ah04a_2', 'max'),
        count=('ent', 'size')
    ).reset_index()

    # Sort by state for consistent output
    final_grouped = final_grouped.sort_values('ent')

    return final_grouped[['ent', 'avg_age', 'max_value', 'count']]