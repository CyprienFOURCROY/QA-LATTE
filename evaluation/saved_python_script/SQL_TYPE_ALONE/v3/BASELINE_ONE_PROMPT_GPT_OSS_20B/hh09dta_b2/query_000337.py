import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    merged = pd.merge(df_portad, df_vlh[['folio', 'vlh04']], on='folio', how='inner')
    avg_age_unsafe = merged.loc[merged['vlh04'] == 3, 'edad'].mean()
    filtered = merged.loc[(merged['vlh04'] == 2) & (merged['edad'] > avg_age_unsafe), ['folio', 'ls', 'edad']]
    result = filtered.sort_values('edad', ascending=False).head(11)
    return result