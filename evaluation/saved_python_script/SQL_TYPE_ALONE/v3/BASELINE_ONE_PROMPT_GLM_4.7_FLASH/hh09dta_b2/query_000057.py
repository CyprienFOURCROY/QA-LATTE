import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_vlh = tables["ii_vlh"]

    avg_age = df_portad['edad'].mean()

    df_merged = pd.merge(df_portad, df_nna, on='folio', how='inner')
    df_merged = pd.merge(df_merged, df_vlh, on='folio', how='inner')

    mask = (
        (df_merged['nna01'] == 1) &
        (df_merged['vlh18a'] > 0) &
        (df_merged['edad'] > avg_age)
    )
    df_filtered = df_merged[mask]

    df_unique = df_filtered.drop_duplicates(subset=['folio'])

    df_sorted = df_unique.sort_values(by='edad', ascending=False)

    result = df_sorted.head(9)

    return result[['folio', 'edad', 'nna01', 'vlh18a']]