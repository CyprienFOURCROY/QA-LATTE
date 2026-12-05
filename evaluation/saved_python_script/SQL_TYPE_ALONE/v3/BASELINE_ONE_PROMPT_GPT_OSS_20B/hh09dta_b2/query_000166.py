import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_inr = tables["ii_inr"]
    df_vlh = tables["ii_vlh"]
    df_portad = tables["ii_portad"]
    
    # Merge inr and vlh on folio and filter conditions
    df = pd.merge(
        df_inr[['folio', 'inr05a_1']],
        df_vlh[['folio', 'vlh08a']],
        on='folio',
        how='inner'
    )
    df = df[(df['inr05a_1'] == 1) & (df['vlh08a'] == 1)]
    
    # Merge with portad to get state and age
    df = pd.merge(
        df,
        df_portad[['folio', 'ent', 'edad']],
        on='folio',
        how='inner'
    )
    
    # Group by state, compute average age and count
    result = (
        df.groupby('ent')
        .agg(average_age=('edad', 'mean'), count=('edad', 'size'))
        .reset_index()
        .query('count >= 2')
        .sort_values('average_age', ascending=False)
        .head(5)
        .rename(columns={'ent': 'State'})
    )
    
    return result[['State', 'average_age', 'count']]