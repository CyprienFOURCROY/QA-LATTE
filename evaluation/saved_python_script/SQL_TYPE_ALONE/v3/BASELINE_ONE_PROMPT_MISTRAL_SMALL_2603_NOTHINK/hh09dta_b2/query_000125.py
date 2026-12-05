import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]

    # Filter households where HHM owns/shares non-ag business is "Yes" (nna01 == 1)
    nna_yes = df_nna[df_nna['nna01'] == 1.0]

    # Merge with portad to get age
    merged = pd.merge(nna_yes, df_portad, on='folio', how='left')

    # Merge with ah to get electronic device values
    merged = pd.merge(merged, df_ah, on=['folio', 'ls'], how='left')

    # Calculate total value electronic device (ah04e_2), missing as 0
    merged['ah04e_2'] = merged['ah04e_2'].fillna(0)

    # Calculate total last 12 months quantity sold dairy products (inr03a), missing as 0
    merged['inr03a'] = merged['inr03a'].fillna(0)

    # Select required columns
    result = merged[['folio', 'edad', 'ah04e_2', 'inr03a', 'nna02']]

    # Rename columns for clarity
    result = result.rename(columns={
        'folio': 'Household ID',
        'edad': 'Age Interviewed',
        'ah04e_2': 'Value electronic device',
        'inr03a': 'Last 12 months quantity sold: dairy products',
        'nna02': 'Last 12 months number non-ag business owned/shared'
    })

    return result