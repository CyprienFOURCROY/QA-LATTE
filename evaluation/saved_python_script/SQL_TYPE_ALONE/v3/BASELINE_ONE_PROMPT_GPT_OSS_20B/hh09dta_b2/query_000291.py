import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df = df_portad.merge(df_vlh[['folio', 'vlh08a']], on='folio', how='inner')
    df_filtered = df[df['vlh08a'] == 1]
    grouped = (
        df_filtered
        .groupby('ent')
        .agg(count=('folio', 'nunique'), avg_age=('edad', 'mean'))
        .reset_index()
    )
    grouped = grouped[grouped['count'] >= 100]
    grouped = grouped.sort_values('avg_age', ascending=False).head(5)
    result = grouped[['ent', 'avg_age']].rename(columns={'ent': 'State', 'avg_age': 'average_age'})
    return result