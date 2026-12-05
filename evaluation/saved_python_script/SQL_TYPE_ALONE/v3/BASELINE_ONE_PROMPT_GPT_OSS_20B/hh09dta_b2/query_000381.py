import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df = df_portad.merge(df_vlh[['folio', 'vlh04', 'vlh18a']], on='folio', how='inner')
    df_filtered = df[df['vlh04'].isin([1, 2])]
    agg = df_filtered.groupby('ent')['vlh18a'].mean()
    agg = agg[agg > 0]
    top5 = agg.sort_values(ascending=False).head(5).reset_index()
    top5 = top5.rename(columns={'vlh18a': 'average_vlh18a'})
    return top5