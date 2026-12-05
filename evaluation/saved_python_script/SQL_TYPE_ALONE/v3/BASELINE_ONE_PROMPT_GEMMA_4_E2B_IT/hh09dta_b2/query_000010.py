import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_vlh_enriched = tables["ii_vlh_enriched"]
    df_ah = tables["ii_ah"]

    # 1. Filter households where "Last 12 months HHM produce/sell dairy food" is "Yes" (inr02a == '1')
    df_dairy_producers = df_vlh_enriched[df_vlh_enriched['inr02a'] == '1'].copy()

    # 2. Merge with ii_ah to get electronic device values
    df_merged = pd.merge(
        df_dairy_producers[['folio']],
        df_ah[['folio', 'ah04e_1', 'ah04e_2']],
        on='folio',
        how='inner'
    )

    # 3. Calculate the total "Value electronic device" (ah04e_1 + ah04e_2), treating missing values as 0
    df_merged['Total_Value_Electronic_Device'] = (
        df_merged['ah04e_1'].fillna(0) + df_merged['ah04e_2'].fillna(0)
    )

    # 4. Calculate the average
    average_value = df_merged['Total_Value_Electronic_Device'].mean()

    return pd.DataFrame(
        {"average_value": [average_value]}
    )