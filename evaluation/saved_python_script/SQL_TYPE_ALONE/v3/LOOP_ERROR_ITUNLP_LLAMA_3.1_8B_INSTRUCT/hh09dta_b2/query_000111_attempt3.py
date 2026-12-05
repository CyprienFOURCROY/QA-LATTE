import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households for which the answer to "Last 5 years HH: disease/accident/hospital HHM?" is "Yes"
    df_filtered = df_in[df_in['in01a2_1'] == 3]

    # Filter households with non-missing "Amount received directly Other Government Program"
    df_filtered = df_filtered[df_filtered['in02a10_1'].notna()]

    # Group by "State" and calculate the average "Amount received directly Other Government Program"
    df_grouped = df_filtered.groupby('ent')['in02a10_1'].mean().reset_index()

    # Filter households with average "Amount received directly Other Government Program" greater than 1000
    df_filtered_avg = df_grouped[df_grouped['in02a10_1'] > 1000]

    return df_filtered_avg