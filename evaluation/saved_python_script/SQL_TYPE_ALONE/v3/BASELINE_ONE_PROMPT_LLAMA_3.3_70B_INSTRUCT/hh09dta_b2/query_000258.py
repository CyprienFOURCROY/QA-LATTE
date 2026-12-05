import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_vlh = tables["ii_vlh"]

    df_merged = pd.merge(df_portad, df_inr, on='folio')
    df_merged = pd.merge(df_merged, df_vlh, on='folio')

    df_filtered = df_merged[(df_merged['vlh04'] == 1) & (df_merged['inr05c_1'] == 1)]

    df_grouped = df_filtered.groupby('ent')['edad'].agg(['mean', 'count']).reset_index()
    df_grouped = df_grouped.sort_values(by='mean', ascending=False).head(5)

    return df_grouped[['ent', 'mean', 'count']].rename(columns={'mean': 'average_age', 'count': 'num_households'})