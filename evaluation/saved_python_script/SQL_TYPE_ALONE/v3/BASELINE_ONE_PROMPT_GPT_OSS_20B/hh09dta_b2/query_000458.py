import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_crh = tables["ii_crh"]
    df = df_portad.merge(df_vlh[['folio', 'vlh04']], on='folio', how='inner')
    df = df.merge(df_crh[['folio', 'crh02_1', 'crh02_2']], on='folio', how='inner')
    df = df[(df['vlh04'].isin([1, 2])) & (df['crh02_1'] == 1)]
    agg = df.groupby('ent')['crh02_2'].mean()
    top = agg.sort_values(ascending=False).head(5).reset_index()
    top = top.rename(columns={'crh02_2': 'average_value'})
    return top