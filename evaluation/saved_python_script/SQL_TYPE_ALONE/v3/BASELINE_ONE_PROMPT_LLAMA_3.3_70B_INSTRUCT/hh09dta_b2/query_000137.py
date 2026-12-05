import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_inr = tables["ii_inr"]
    df_ah = df_ah[(df_ah['ah03a'] == 1) & (df_ah['ah04a_1'] == 1)]
    df_inr = df_inr[(df_inr['inr02a'] == 1)]
    df_inr = df_inr.merge(df_ah, on='folio', how='inner')
    avg_value = df_inr['ah04a_2'].mean()
    result = df_inr[(df_inr['ah04a_2'] >= avg_value)]
    return pd.DataFrame({
        "Household ID": result['folio'],
        "HHM owns living house?": result['ah03a'],
        "Value living house": result['ah04a_2']
    })