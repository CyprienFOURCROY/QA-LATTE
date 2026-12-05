import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]

    merged_df = pd.merge(df_portad, df_in, on='folio')
    merged_df = pd.merge(merged_df, df_crh, on='folio')

    filtered_df = merged_df[(merged_df['crh02_1'] == 1)]
    filtered_df = filtered_df.dropna(subset=['crh02_2', 'ent', 'edad'])

    grouped_df = filtered_df.groupby('ent')['crh02_2'].mean().reset_index()
    grouped_df = grouped_df.sort_values(by='crh02_2', ascending=False).head(5)

    result_df = pd.merge(grouped_df, filtered_df, on='ent')
    result_df = result_df.groupby('ent')[['crh02_2', 'edad']].mean().reset_index()

    return result_df