import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df = df_portad.merge(df_in[['folio', 'in02a10']], on='folio', how='inner')
    max_df = df.groupby('ent', as_index=False)['in02a10'].max()
    top5 = max_df.sort_values('in02a10', ascending=False).head(5)
    top5 = top5.rename(columns={'ent': 'State', 'in02a10': 'max_amount'})
    return top5