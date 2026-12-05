import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_vlh = tables["ii_vlh"]
    df_inr = tables["ii_inr"]
    df_ah = tables["ii_ah"]

    # Filter households with vlh13a >= 1
    vlh_subset = df_vlh[df_vlh['vlh13a'] >= 1]

    # Calculate average vlh13a for these households
    avg_robbed = vlh_subset['vlh13a'].mean()

    # Filter households with vlh13a > avg_robbed
    vlh_high = vlh_subset[vlh_subset['vlh13a'] > avg_robbed]

    # Filter households with inr02d == 1 (Yes)
    inr_egg = df_inr[df_inr['inr02d'] == 1.0]

    # Find common folios
    common_folios = set(vlh_high['folio'].tolist()) & set(inr_egg['folio'].tolist())

    # Filter ah table
    ah_final = df_ah[df_ah['folio'].isin(common_folios)]

    # Calculate average ah04f_2, treating NaN as 0
    values = ah_final['ah04f_2'].fillna(0)
    avg_value = values.mean()

    return pd.DataFrame({"average_value": [avg_value]})