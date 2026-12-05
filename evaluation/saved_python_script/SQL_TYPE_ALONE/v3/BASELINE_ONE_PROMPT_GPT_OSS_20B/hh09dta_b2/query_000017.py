import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df = pd.merge(df_portad[['folio', 'ent']], df_vlh[['folio', 'vlh18a']], on='folio', how='inner')
    df_oaxaca = df[df['ent'] == 20]
    avg = df_oaxaca['vlh18a'].mean()
    result = df_oaxaca[df_oaxaca['vlh18a'] > avg][['folio', 'vlh18a']].reset_index(drop=True)
    return result