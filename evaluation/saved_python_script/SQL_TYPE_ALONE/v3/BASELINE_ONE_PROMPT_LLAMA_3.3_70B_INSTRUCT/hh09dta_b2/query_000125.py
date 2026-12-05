import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_inr = tables["ii_inr"]
    df_nna = tables["ii_nna"]

    # Merge tables on 'folio' and 'ls'
    merged_df = pd.merge(df_portad, df_ah, on='folio')
    merged_df = pd.merge(merged_df, df_inr, on='folio')
    merged_df = pd.merge(merged_df, df_nna, on='folio')

    # Filter households whose "HHM owns/shares non-ag business" is "Yes"
    filtered_df = merged_df[merged_df['nna01'] == 1.0]

    # Calculate total "Value electronic device" (missing values count as 0)
    filtered_df['ah04e_2'] = filtered_df['ah04e_2'].fillna(0)

    # Calculate total "Last 12 months quantity sold: dairy products" (missing values count as 0)
    filtered_df['inr03a'] = filtered_df['inr03a'].fillna(0)

    # Select required columns
    result_df = filtered_df[['folio', 'edad', 'ah04e_2', 'inr03a', 'nna02']]

    # Rename columns
    result_df = result_df.rename(columns={
        'folio': 'Household ID',
        'edad': 'Age Interviewed',
        'ah04e_2': 'Value electronic device',
        'inr03a': 'Last 12 months quantity sold: dairy products',
        'nna02': 'Last 12 months number non-ag business owned/shared'
    })

    return result_df