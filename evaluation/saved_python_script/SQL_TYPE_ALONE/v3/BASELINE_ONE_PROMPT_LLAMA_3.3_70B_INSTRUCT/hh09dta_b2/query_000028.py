import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]

    merged_df = pd.merge(df_portad, df_ah, on=['folio', 'ls'])
    merged_df = pd.merge(merged_df, df_in, on=['folio'])

    filtered_df = merged_df[(merged_df['ah03d'] == 3) & (merged_df['in02a10'] > 0)]

    state_avg_age = filtered_df.groupby('ent')['edad'].agg(['mean', 'count']).reset_index()
    state_avg_age.columns = ['State', 'Average Age', 'Count']

    min_count = state_avg_age['Count'].min()
    max_avg_age = state_avg_age[state_avg_age['Count'] >= min_count]['Average Age'].max()
    result_df = state_avg_age[(state_avg_age['Average Age'] == max_avg_age) & (state_avg_age['Count'] >= min_count)].sort_values(by='Count', ascending=False).head(5)

    return result_df[['State', 'Average Age', 'Count']]