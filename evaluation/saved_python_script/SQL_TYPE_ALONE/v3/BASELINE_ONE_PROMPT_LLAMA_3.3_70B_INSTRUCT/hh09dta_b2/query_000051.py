import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_ah = tables["ii_ah"]

    merged_df = pd.merge(df_portad, df_inr, on='folio')
    merged_df = pd.merge(merged_df, df_ah, on=['folio', 'ls'])

    filtered_df = merged_df[
        (merged_df['rel'] == 20) &
        (merged_df['inr02a'] == 1) &
        (merged_df['ah03a'] == 1)
    ]

    state_counts = filtered_df['ent'].value_counts()
    valid_states = state_counts[state_counts >= 5].index

    result_df = filtered_df[filtered_df['ent'].isin(valid_states)].groupby('ent')['edad'].agg(['mean', 'count']).reset_index()
    result_df = result_df.sort_values(by='mean', ascending=False).head(5)

    return result_df