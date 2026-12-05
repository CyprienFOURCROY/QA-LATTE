import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_in = tables["ii_in"]

    merged_df = pd.merge(df_portad, df_vlh, on='folio')
    merged_df = pd.merge(merged_df, df_in, on='folio')

    filtered_df = merged_df[(merged_df['edad'] > 40) & (merged_df['vlh04'] == 3) & (merged_df['in02a10'] > 0)]

    average_amount = filtered_df['in02a10'].mean()

    return pd.DataFrame({"average_amount": [average_amount]})