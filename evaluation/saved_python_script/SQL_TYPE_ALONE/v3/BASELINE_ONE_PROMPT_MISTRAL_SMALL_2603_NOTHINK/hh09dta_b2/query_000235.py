import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]
    df_vlh = tables["ii_vlh"]

    # Merge tables on folio and ls
    merged = pd.merge(df_portad, df_ah, on=['folio', 'ls'], how='inner')
    merged = pd.merge(merged, df_nna, on='folio', how='inner')
    merged = pd.merge(merged, df_vlh, on='folio', how='inner')

    # Filter conditions:
    # 1. "Value electronic device?" is "Yes" (ah04e_1 == 1)
    # 2. "HHM owns/shares non-ag business" is "Yes" (nna01 == 1)
    # 3. "Total times entered rob house/business/parcel since 2005" > 0 (vlh18a > 0)
    filtered = merged[
        (merged['ah04e_1'] == 1) &
        (merged['nna01'] == 1) &
        (merged['vlh18a'] > 0)
    ]

    # Compute "Value electronic device" as ah04e_2, with missing values as 0
    filtered['value_electronic'] = filtered['ah04e_2'].fillna(0)

    # Calculate average
    avg_value = filtered['value_electronic'].mean()

    return pd.DataFrame({"average_total_value_electronic": [avg_value]})