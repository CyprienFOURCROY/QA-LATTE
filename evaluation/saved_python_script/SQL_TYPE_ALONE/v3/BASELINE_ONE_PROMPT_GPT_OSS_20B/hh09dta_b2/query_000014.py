import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df = df_portad.merge(df_vlh[['folio', 'vlh13']], on='folio', how='inner')
    df_filtered = df[df['vlh13'] > 0]
    result = (
        df_filtered
        .groupby('ent')['edad']
        .mean()
        .reset_index(name='average_age')
        .sort_values('average_age', ascending=False)
        .head(5)
    )
    return result