import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah_enriched = tables["ii_ah_enriched"]

    # 1. Merge the tables
    df_merged = pd.merge(df_portad, df_in, on='folio', how='inner')
    df_merged = pd.merge(df_merged, df_ah_enriched, on=['folio', 'ls'], how='inner')

    # 2. Filter households where "Amount received directly Other Government Program" (in02a10) is greater than 0
    df_filtered = df_merged[df_merged['in02a10'] > 0].copy()

    # 3. Calculate the average "Value living house" (ah04a_2) per State (ent), ignoring missing values
    state_stats = df_filtered.groupby('ent').agg(
        avg_value_living_house=('ah04a_2', 'mean'),
        household_count=('folio', 'count')
    ).reset_index()

    # 4. Filter states where the average "Value living house" is at least 50000
    state_stats = state_stats[state_stats['avg_value_living_house'] >= 50000]

    # 5. Sort and select the top 5 states with the highest average "Value living house"
    top_5_states = state_stats.sort_values(by='avg_value_living_house', ascending=False).head(5)

    # 6. Format the output
    result = top_5_states[['ent', 'avg_value_living_house', 'household_count']]
    
    return result