import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Filter households that received Liconsa Milk
    df_in_filtered = df_in[df_in['in03a'] == 1.0]

    # Merge with ii_ah table
    df_merged = pd.merge(df_in_filtered, df_ah, on='folio')

    # Fill missing values with 0
    df_merged['ah04e_2'] = df_merged['ah04e_2'].fillna(0)

    # Group by household and sum the value of electronic devices
    df_grouped = df_merged.groupby('folio')['ah04e_2'].sum().reset_index()

    # Sort the households by the total value of electronic devices in descending order
    df_sorted = df_grouped.sort_values(by='ah04e_2', ascending=False).head(10)

    # Merge with the original ii_ah table to get all recorded information
    df_result = pd.merge(df_sorted, df_ah, on='folio')

    return df_result