import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_crh = df_crh[df_crh['crh02_1'] == 1]
    df_crh['crh02_2'] = df_crh['crh02_2'].fillna(0)
    df_crh = df_crh.groupby('folio')['crh02_2'].sum().reset_index()
    df_crh = df_crh.groupby('folio').size().reset_index(name='count')
    df_crh = df_crh[df_crh['count'] >= 50]
    df_crh = df_crh.merge(df_crh.groupby('folio')['count'].sum().reset_index(), on='folio', how='left')
    df_crh = df_crh.rename(columns={'count_x': 'count', 'count_y': 'total_count'})
    df_crh = df_crh.drop(columns=['total_count'])
    df_crh = df_crh.sort_values(by='count', ascending=False).head(10)
    df_crh = df_crh.merge(tables["ii_crh"], on='folio', how='left')
    df_crh['crh02_2'] = df_crh['crh02_2'].fillna(0)
    df_crh = df_crh.groupby('folio')['crh02_2'].sum().reset_index()
    df_crh = df_crh.sort_values(by='crh02_2', ascending=False)
    return df_crh