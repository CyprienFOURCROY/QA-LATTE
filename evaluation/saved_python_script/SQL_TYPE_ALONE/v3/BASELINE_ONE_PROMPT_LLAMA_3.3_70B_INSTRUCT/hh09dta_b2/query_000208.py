import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    merged_df = pd.merge(df_portad, df_in, on='folio')
    merged_df = pd.merge(merged_df, df_ah, on=['folio', 'ls'])

    filtered_df = merged_df[(merged_df['edad'] > 30) & (merged_df['ah03d1'] == 1) & (merged_df['in02a10'] > 0)]

    state_avg_value = filtered_df.groupby('ent')['ah04a_2'].mean().reset_index()
    top_3_states = state_avg_value.nlargest(3, 'ah04a_2')[['ent', 'ah04a_2']]

    return top_3_states