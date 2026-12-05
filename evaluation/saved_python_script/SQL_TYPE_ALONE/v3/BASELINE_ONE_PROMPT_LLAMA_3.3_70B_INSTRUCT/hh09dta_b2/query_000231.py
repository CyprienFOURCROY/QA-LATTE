import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_nna = tables["ii_nna"]
    df_portad = tables["ii_portad"]

    df_nna = df_nna[df_nna['nna01'] == 1.0]
    df_nna = df_nna.dropna(subset=['nna02'])

    df_merged = pd.merge(df_nna, df_portad, on='folio', how='inner')

    df_grouped = df_merged.groupby('ent')['nna02'].agg(['mean', 'count']).reset_index()
    df_grouped = df_grouped[df_grouped['mean'] >= 0].sort_values(by='mean', ascending=False).head(5)

    return df_grouped[['ent', 'mean', 'count']]