import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_in = tables["ii_in"]
    df_portad = tables["ii_portad"]

    # Filter households with "Amount received directly Other Government Program" greater than 0
    df_filtered = df_in[df_in['in02a10'] > 0]

    # Merge with ii_portad to get the "State"
    df_merged = pd.merge(df_filtered, df_portad, on='folio')

    # Group by "State" and calculate the average of "Amount received directly Other Government Program"
    df_grouped = df_merged.groupby('ent')['in02a10'].mean().reset_index()

    # Sort the values in descending order and get the top 5
    df_sorted = df_grouped.sort_values(by='in02a10', ascending=False).head(5)

    return df_sorted