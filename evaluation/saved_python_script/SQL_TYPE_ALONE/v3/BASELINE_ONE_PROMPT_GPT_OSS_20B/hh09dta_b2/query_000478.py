import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_inr = tables["ii_inr"]
    
    df = df_portad.merge(df_vlh[['folio', 'vlh04']], on='folio', how='inner')
    df = df.merge(df_inr[['folio', 'inr02a']], on='folio', how='inner')
    
    df_filtered = df[(df['vlh04'].isin([1, 2])) & (df['inr02a'] == 1)]
    
    result = (
        df_filtered
        .groupby('ent')['edad']
        .mean()
        .reset_index()
        .rename(columns={'ent': 'State', 'edad': 'average_age'})
        .sort_values('average_age', ascending=False)
        .head(5)
        .reset_index(drop=True)
    )
    
    return result