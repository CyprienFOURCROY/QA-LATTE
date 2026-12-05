import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    merged = df_portad.merge(df_crh[['folio', 'crh02_2']], on='folio', how='inner')
    grouped = merged.groupby('ent')['crh02_2'].mean().reset_index()
    top10 = grouped.sort_values('crh02_2', ascending=False).head(10)
    return top10.rename(columns={'crh02_2': 'average_owed'})