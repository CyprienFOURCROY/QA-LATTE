import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]

    # Filter households whose "HHM owns/shares non-ag business" is "Yes"
    df_nna_filtered = df_nna[df_nna['nna01'] == 1]

    # Merge df_ah and df_nna_filtered on 'folio'
    df_merged = pd.merge(df_ah, df_nna_filtered, on='folio')

    # Compute average "Value electronic device" ignoring missing values
    avg_value_electronic_device = df_merged['ah04e_2'].dropna().mean()

    # Filter households whose "Value electronic device" is greater than the average
    df_result = df_ah[(df_ah['ah04e_2'] > avg_value_electronic_device) & (~df_ah['ah04e_2'].isna())]

    # Select "Household ID" and "Value electronic device"
    df_result = df_result[['folio', 'ah04e_2']]

    return df_result