import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_nna = tables["ii_nna"]
    df_in = tables["ii_in"]

    # Filter households where "HHM owns/shares non-ag business" is "Yes"
    df_nna_filtered = df_nna[df_nna["nna01"] == 1.0]

    # Merge df_nna_filtered with df_in on 'folio'
    df_merged = pd.merge(df_nna_filtered, df_in, on='folio')

    # Replace missing values in 'in02a10' with 0
    df_merged['in02a10'] = df_merged['in02a10'].fillna(0)

    # Calculate average "Amount received directly Other Government Program" over all households
    avg_in02a10 = df_in['in02a10'].dropna().mean()

    # Filter households where total "Amount received directly Other Government Program" is greater than the average
    df_filtered = df_merged[df_merged['in02a10'] > avg_in02a10]

    # Sort df_filtered by 'in02a10' in descending order and select top 10 households
    df_top_10 = df_filtered.sort_values(by='in02a10', ascending=False).head(10)

    return df_top_10