import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_vlh = tables["ii_vlh"]

    avg_age = df_portad['edad'].mean()

    merged = pd.merge(df_portad, df_nna, on='folio', how='inner')
    merged = pd.merge(merged, df_vlh, on='folio', how='inner')

    filtered = merged[
        (merged['nna01'] == 1) &
        (merged['vlh18a'] > 0) &
        (merged['edad'] > avg_age)
    ]

    result = filtered.sort_values('edad', ascending=False).head(9)[['folio', 'edad', 'nna01', 'vlh18a']]
    result.columns = ['Household ID', 'Age Interviewed', 'HHM owns/shares non-ag business', 'Total times entered rob house/business/parcel since 2005']

    return result