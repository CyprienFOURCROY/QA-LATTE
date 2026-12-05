import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]

    # Filter households that feel unsafe or very unsafe at home
    df_vlh_unsafe = df_vlh[(df_vlh['vlh04'] == 3) | (df_vlh['vlh04'] == 4)]

    # Merge df_crh and df_vlh_unsafe on 'folio'
    df_merged = pd.merge(df_crh, df_vlh_unsafe, on='folio', how='inner')

    # Compute average "Last 12 months money value in pesos owed credit/loans" for households that feel unsafe or very unsafe at home
    avg_debt = df_merged['crh02_2'].mean(skipna=True)

    # Filter households whose "Last 12 months money value in pesos owed credit/loans" is greater than the average
    df_result = df_crh[(df_crh['crh02_2'] > avg_debt) & (df_crh['crh02_2'].notna())]

    # Merge df_result with df_vlh on 'folio'
    df_result = pd.merge(df_result, df_vlh, on='folio', how='inner')

    # Select required columns
    df_result = df_result[['folio', 'crh02_2', 'vlh04']]

    return df_result