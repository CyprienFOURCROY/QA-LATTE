import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df = df_portad[['ent', 'folio']].merge(df_su[['folio', 'su231']], on='folio', how='left')
    df['su231'] = df['su231'].fillna(0)
    result = df.groupby('ent', as_index=False)['su231'].max()
    result = result.rename(columns={'su231': 'max_su231'})
    return result