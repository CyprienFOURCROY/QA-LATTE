import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df = pd.merge(
        df_portad[['folio', 'ent', 'edad']],
        df_crh[['folio', 'crh03_1']],
        on='folio',
        how='inner'
    )
    df_filtered = df[df['crh03_1'] == 1]
    grouped = (
        df_filtered
        .groupby('ent')
        .agg(average_age=('edad', 'mean'), count=('edad', 'size'))
        .reset_index()
    )
    grouped = grouped[grouped['count'] >= 5]
    result = grouped.sort_values('average_age', ascending=False).head(5)
    return result[['ent', 'average_age', 'count']].rename(columns={'ent': 'State'})