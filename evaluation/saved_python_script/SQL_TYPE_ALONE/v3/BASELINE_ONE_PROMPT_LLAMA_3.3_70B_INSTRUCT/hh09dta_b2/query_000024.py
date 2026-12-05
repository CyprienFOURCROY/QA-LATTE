import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_ah = tables["ii_ah"]

    merged_df = pd.merge(df_portad, df_vlh, on='folio')
    merged_df = pd.merge(merged_df, df_ah, on=['folio', 'ls'])

    merged_df = merged_df.dropna(subset=['ent', 'vlh18a'])

    avg_vlh18a = merged_df.groupby('ent')['vlh18a'].mean().reset_index()

    top_5_states = avg_vlh18a.nlargest(5, 'vlh18a')

    return top_5_states