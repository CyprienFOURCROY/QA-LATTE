import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_inr = tables["ii_inr"]
    df_nna = tables["ii_nna"]

    # Filter households where "HHM owns/shares non-ag business" is "Yes" (nna01 == 1)
    # We join on 'folio'
    df_filtered = df_nna[df_nna['nna01'] == 1.0]

    # Merge with portad to get 'edad'
    df_merged = df_filtered.merge(df_portad[['folio', 'edad']], on='folio', how='left')

    # Merge with ah to get 'ah04e_2' (Value electronic device)
    df_merged = df_merged.merge(df_ah[['folio', 'ah04e_2']], on='folio', how='left')

    # Merge with inr to get 'inr03a' (Last 12 months quantity sold: dairy products)
    df_merged = df_merged.merge(df_inr[['folio', 'inr03a']], on='folio', how='left')

    # Select and rename columns
    result = df_merged[['folio', 'edad', 'ah04e_2', 'inr03a', 'nna02']].copy()

    # Handle missing values: count as 0
    result['ah04e_2'] = result['ah04e_2'].fillna(0)
    result['inr03a'] = result['inr03a'].fillna(0)

    # Rename columns to match request
    result = result.rename(columns={
        'folio': 'Household ID',
        'edad': 'Age Interviewed',
        'ah04e_2': 'Value electronic device',
        'inr03a': 'Last 12 months quantity sold: dairy products',
        'nna02': 'Last 12 months number non-ag business owned/shared'
    })

    return result