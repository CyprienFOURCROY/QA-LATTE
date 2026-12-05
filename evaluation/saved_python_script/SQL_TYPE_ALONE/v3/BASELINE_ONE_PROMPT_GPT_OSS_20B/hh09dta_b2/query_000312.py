import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_inr = tables["ii_inr"]
    df = df_ah.merge(df_inr[['folio', 'inr02a']], on='folio', how='inner')
    df_mv = df[df['ah03d'] == 1].copy()
    df_avg = df[(df['ah03d'] == 1) & (df['inr02a'] == 1)]
    avg_val = df_avg['ah04d_2'].mean()
    df_filtered = df_mv[df_mv['ah04d_2'] >= avg_val]
    df_filtered = df_filtered.drop_duplicates(subset='folio', keep='first')
    df_filtered = df_filtered.sort_values(by='ah04d_2', ascending=False)
    result = df_filtered[['folio', 'ah03d', 'ah04d_2']].head(5).reset_index(drop=True)
    return result