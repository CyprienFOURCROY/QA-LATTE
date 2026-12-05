import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_se = tables["ii_se"]
    df_in = tables["ii_in"]
    df_portad = tables["ii_portad"]

    # Filter households where the answer to "Last 5 years HH: disease/accident/hospital HHM?" is "Yes"
    df_se_filtered = df_se[df_se['se01b'] == 1.0]

    # Merge the filtered dataframe with the 'in' table
    df_merged = pd.merge(df_se_filtered, df_in, on='folio')

    # Merge the merged dataframe with the 'portad' table
    df_merged = pd.merge(df_merged, df_portad, on='folio')

    # Group by 'State' and calculate the average "Amount received directly Other Government Program"
    df_grouped = df_merged.groupby('ent')['in02a10'].mean().reset_index()

    # Filter the grouped dataframe to include only those whose average "Amount received directly Other Government Program" is greater than 1000
    df_filtered = df_grouped[df_grouped['in02a10'] > 1000]

    return df_filtered