import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    merged = df_portad.merge(df_vlh[['folio', 'vlh18a']], on='folio', how='inner')
    grouped = merged.groupby('ent')['vlh18a'].mean().reset_index(name='average_vlh18a')
    top5 = grouped.sort_values('average_vlh18a', ascending=False).head(5)
    return top5