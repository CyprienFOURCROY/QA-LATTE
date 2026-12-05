import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    merged = pd.merge(df_portad[['folio', 'ent']], df_vlh[['folio', 'vlh18a']], on='folio', how='inner')
    dedup = merged.drop_duplicates(subset='folio')
    result = (
        dedup.groupby('ent')
        .agg(num_households=('folio', 'nunique'), avg_vlh18a=('vlh18a', 'mean'))
        .reset_index()
    )
    result = result[result['num_households'] >= 5]
    result = result.sort_values(by='avg_vlh18a', ascending=False).reset_index(drop=True)
    return result