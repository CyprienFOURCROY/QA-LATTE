import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    merged = df_in.merge(df_portad[['folio', 'ent']], on='folio', how='inner')
    filtered = merged[merged['in01a3_1'] == 1]
    result = filtered.groupby('ent').size().reset_index(name='total')
    return result