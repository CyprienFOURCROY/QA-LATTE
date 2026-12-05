import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df = df_portad.merge(df_crh[['folio', 'crh02_1']], on='folio', how='inner')
    df_filtered = df[df['crh02_1'] == 1]
    result = (
        df_filtered.groupby('ent', as_index=False)['edad']
        .mean()
        .rename(columns={'edad': 'average_age', 'ent': 'State'})
        .sort_values('average_age', ascending=False)
        .head(5)
    )
    return result