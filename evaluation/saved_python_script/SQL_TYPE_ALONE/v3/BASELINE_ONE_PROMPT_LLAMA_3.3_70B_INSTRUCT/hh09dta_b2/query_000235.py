import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]
    df_vlh = tables["ii_vlh"]

    df_ah['ah04e_2'] = df_ah['ah04e_2'].fillna(0)
    df_ah['ah04e_1'] = df_ah['ah04e_1'].apply(lambda x: 1 if x == 1 else 0)

    df_nna['nna01'] = df_nna['nna01'].apply(lambda x: 1 if x == 1 else 0)

    df_vlh['vlh18a'] = df_vlh['vlh18a'].fillna(0)

    merged_df = pd.merge(df_ah, df_nna, on='folio')
    merged_df = pd.merge(merged_df, df_vlh, on='folio')

    filtered_df = merged_df[(merged_df['ah04e_1'] == 1) & (merged_df['nna01'] == 1) & (merged_df['vlh18a'] > 0)]

    average_value = filtered_df['ah04e_2'].mean()

    return pd.DataFrame({"average_value": [average_value]})