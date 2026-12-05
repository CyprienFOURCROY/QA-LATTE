import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df = df_portad[['folio', 'ent']].drop_duplicates().merge(
        df_in[['folio', 'in02a10']], on='folio', how='inner'
    )
    grp = (
        df.groupby('ent')
        .agg(
            households=('folio', 'nunique'),
            avg_amount=('in02a10', 'mean')
        )
        .reset_index()
    )
    result = (
        grp[(grp['households'] >= 10) & (grp['avg_amount'] > 0)]
        .sort_values('avg_amount', ascending=False)
        .head(5)
        .rename(columns={'ent': 'State', 'avg_amount': 'average_amount'})
    )
    return result[['State', 'average_amount', 'households']]