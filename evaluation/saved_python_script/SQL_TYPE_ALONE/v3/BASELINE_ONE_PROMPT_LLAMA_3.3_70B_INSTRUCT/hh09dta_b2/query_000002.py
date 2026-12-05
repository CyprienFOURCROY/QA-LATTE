import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_vlh = tables["ii_vlh"]
    df_vlh = df_vlh[(df_vlh['vlh04'] == 3) | (df_vlh['vlh04'] == 4)]

    df_vlh_avg = tables["ii_vlh"]
    df_vlh_avg = df_vlh_avg[df_vlh_avg['vlh08a'] == 1]
    df_vlh_avg = df_vlh_avg.dropna(subset=['vlh03'])
    avg_age = df_vlh_avg['vlh03'].mean()

    df_vlh = df_vlh[df_vlh['vlh03'] < avg_age]

    result = df_vlh[['folio', 'vlh04', 'vlh03']]
    return result