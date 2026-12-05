import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]

    # Filter households that own electronic devices
    df_ah_filtered = df_ah[df_ah['ah03e'] == 1]

    # Merge with portad table
    df_merged = pd.merge(df_ah_filtered, df_portad, on='folio')

    # Filter states with average value of electronic device greater than 10000
    df_merged['ah04e_2'] = df_merged['ah04e_2'].replace({np.nan: 0})
    df_grouped = df_merged.groupby('ent')['ah04e_2'].mean().reset_index()
    df_grouped = df_grouped[df_grouped['ah04e_2'] > 10000]

    # Get top 5 states with highest average value of electronic device
    df_top_5 = df_grouped.nlargest(5, 'ah04e_2')

    return df_top_5