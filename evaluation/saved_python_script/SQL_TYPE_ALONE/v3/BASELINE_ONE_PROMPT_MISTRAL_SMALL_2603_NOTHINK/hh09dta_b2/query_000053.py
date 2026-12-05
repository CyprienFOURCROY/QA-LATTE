import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_in = tables["ii_in"]

    # Filter households where Age Interviewed > 40
    portad_filtered = df_portad[df_portad['edad'] > 40]

    # Merge with vlh to get 'Feel safe at home?' (vlh04)
    merged_vlh = pd.merge(portad_filtered, df_vlh, on='folio', how='inner')
    unsafe_households = merged_vlh[merged_vlh['vlh04'] == 3.0]  # 3.0 means "Unsafe"

    # Merge with in to get 'Amount received directly Other Government Program' (in02a10)
    merged_in = pd.merge(unsafe_households, df_in, on='folio', how='inner')

    # Filter households where amount received > 0
    filtered_in = merged_in[merged_in['in02a10'] > 0]

    # Calculate average of 'Amount received directly Other Government Program'
    avg_amount = filtered_in['in02a10'].mean()

    return pd.DataFrame({"average_amount": [avg_amount]})