import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]
    df = df_crh.merge(df_vlh[['folio', 'vlh04']], on='folio', how='inner')
    df_safe = df[df['vlh04'].isin([3, 4]) & df['crh02_2'].notna()]
    avg = df_safe['crh02_2'].mean()
    result = df[(df['crh02_2'].gt(avg)) & (df['vlh04'].isin([3, 4])) & (df['crh02_2'].notna())]
    return result[['folio', 'crh02_2', 'vlh04']].reset_index(drop=True)