import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_inr = tables["ii_inr"]
    df_portad = tables["ii_portad"]

    # Filter households that produce/sell dairy food
    df_inr_filtered = df_inr[df_inr['inr02a'] == 1]

    # Merge with ii_portad to get state information
    df_merged = pd.merge(df_inr_filtered, df_portad, on='folio')

    # Fill missing values with 0
    df_merged['inr03a'] = df_merged['inr03a'].fillna(0)

    # Group by state and calculate average quantity sold
    df_grouped = df_merged.groupby('ent')['inr03a'].mean().reset_index()

    return df_grouped