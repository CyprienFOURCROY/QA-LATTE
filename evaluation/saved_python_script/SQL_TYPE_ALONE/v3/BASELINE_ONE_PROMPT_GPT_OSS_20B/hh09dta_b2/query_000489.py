import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    merged = df_portad[['folio', 'ent']].merge(df_in[['folio', 'in02a10']], on='folio', how='left')
    merged['in02a10'] = merged['in02a10'].fillna(0)
    result = merged.groupby('ent', as_index=False)['in02a10'].max()
    result = result.rename(columns={'in02a10': 'max_in02a10'})
    return result