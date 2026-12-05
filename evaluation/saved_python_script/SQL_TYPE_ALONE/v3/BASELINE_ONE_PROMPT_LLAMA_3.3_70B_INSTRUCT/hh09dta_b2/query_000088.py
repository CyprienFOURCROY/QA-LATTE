import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_crh = tables["ii_crh"]

    merged_df = pd.merge(df_portad, df_vlh, on='folio')
    merged_df = pd.merge(merged_df, df_crh, on='folio')

    filtered_df = merged_df[(merged_df['edad'] >= 25) & (merged_df['ah03d'] == 1) & (merged_df['crh02_1'] == 1)]

    grouped_df = filtered_df.groupby('ent')[['crh02_2']].mean().reset_index()
    grouped_df = grouped_df.sort_values(by='crh02_2', ascending=False).head(5)

    result_df = grouped_df[['ent', 'crh02_2']]
    result_df['count'] = filtered_df.groupby('ent').size().sort_index().values[:5]

    return result_df