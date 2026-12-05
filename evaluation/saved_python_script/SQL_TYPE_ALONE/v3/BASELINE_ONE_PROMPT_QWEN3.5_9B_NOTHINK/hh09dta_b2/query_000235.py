import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]
    df_vlh = tables["ii_vlh"]
    df_inr = tables["ii_inr"]

    # Merge all tables on 'folio'
    merged = df_portad.merge(df_ah, on='folio', how='inner')
    merged = merged.merge(df_nna, on='folio', how='inner')
    merged = merged.merge(df_vlh, on='folio', how='inner')
    merged = merged.merge(df_inr, on='folio', how='inner')

    # Filter conditions
    # 1. "Value electronic device?" is "Yes" -> ah04e_1 == 1
    # 2. "HHM owns/shares non-ag business" is "Yes" -> nna01 == 1
    # 3. "Total times entered rob house/business/parcel since 2005" > 0 -> vlh18a > 0
    # Note: The question asks for the average of "Value electronic device" (ah04e_2).
    # However, the condition is based on ah04e_1 being "Yes".
    # If ah04e_1 is 1, ah04e_2 contains the value. If not, we treat missing as 0, but the filter ensures we only look at "Yes".
    # The question asks for the average of the "Value" column (ah04e_2) for the filtered set.
    # Missing values in ah04e_2 count as 0.

    mask = (
        (merged['ah04e_1'] == 1) & 
        (merged['nna01'] == 1) & 
        (merged['vlh18a'] > 0)
    )

    filtered_df = merged[mask]

    # Extract the value column. Replace NaN with 0.
    values = filtered_df['ah04e_2'].fillna(0)

    # Calculate average
    avg_value = values.mean()

    return pd.DataFrame({"average_value": [avg_value]})