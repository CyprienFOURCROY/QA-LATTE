import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_nna = tables["ii_nna"]
    
    df = df_portad.merge(df_vlh[['folio', 'vlh04']], on='folio', how='inner')
    df = df.merge(df_nna[['folio', 'nna01', 'nna02']], on='folio', how='inner')
    
    mask = ((df['vlh04'] != 4) | df['vlh04'].isna()) & (df['nna01'] == 1)
    df_filtered = df[mask].copy()
    df_filtered['nna02'] = df_filtered['nna02'].fillna(0)
    
    result = (
        df_filtered
        .groupby('ent')
        .agg(total_nna02=('nna02', 'sum'),
             household_count=('folio', 'count'))
        .reset_index()
        .sort_values('household_count', ascending=False)
    )
    
    return result