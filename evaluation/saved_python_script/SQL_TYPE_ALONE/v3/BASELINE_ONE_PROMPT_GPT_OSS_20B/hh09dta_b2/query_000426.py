import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df = df_portad.merge(df_vlh[['folio', 'vlh04']], on='folio', how='inner')
    df_filtered = df[df['vlh04'].isin([3, 4])]
    grouped = (
        df_filtered
        .groupby('ent')
        .agg(average_age=('edad', 'mean'), count=('folio', 'count'))
        .reset_index()
    )
    result = grouped[(grouped['average_age'] > 40) & (grouped['count'] >= 50)]
    result = result.sort_values('average_age', ascending=False).head(10)
    return result[['ent', 'average_age', 'count']]