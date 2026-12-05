import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]
    
    df = df_portad.merge(df_ah[['folio', 'ls', 'ah03d']], on=['folio', 'ls'], how='inner')
    df = df.merge(df_in[['folio', 'ls', 'in02a10']], on=['folio', 'ls'], how='inner')
    
    df_filtered = df[(df['edad'] > 50) & (df['ah03d'] == 1) & (df['in02a10'] > 0)]
    
    result = (
        df_filtered
        .groupby('ent')
        .agg(average_amount=('in02a10', 'mean'),
             count=('in02a10', 'size'))
        .reset_index()
        .sort_values('average_amount', ascending=False)
    )
    
    return result