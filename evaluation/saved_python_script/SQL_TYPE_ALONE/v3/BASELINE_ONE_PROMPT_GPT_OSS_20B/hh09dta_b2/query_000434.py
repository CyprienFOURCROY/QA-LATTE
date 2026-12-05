import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_portad = tables["ii_portad"]
    df = df_crh.merge(df_portad[['folio', 'ent']], on='folio', how='inner')
    df_filtered = df[df['crh03_1'] == 1].copy()
    df_filtered['crh03_2'] = df_filtered['crh03_2'].fillna(0)
    grouped = df_filtered.groupby('ent', as_index=False)['crh03_2'].mean()
    top5 = grouped.sort_values('crh03_2', ascending=False).head(5)
    top5 = top5.rename(columns={'crh03_2': 'average_value'})
    return top5[['ent', 'average_value']]