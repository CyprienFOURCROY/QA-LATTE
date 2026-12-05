import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_ah = tables["ii_ah"]

    merged_df = pd.merge(df_portad, df_crh, on='folio')
    merged_df = pd.merge(merged_df, df_ah, on=['folio', 'ls'])

    filtered_df = merged_df[(merged_df['ls'] == '01') & (merged_df['ah03a'] == 1) & (merged_df['crh02_1'] == 1)]

    grouped_df = filtered_df.groupby('ent')['edad'].agg(['mean', 'count']).reset_index()
    grouped_df = grouped_df.sort_values(by='mean', ascending=False).head(5)

    return grouped_df[['ent', 'mean', 'count']].rename(columns={'mean': 'average_age', 'count': 'num_households'})