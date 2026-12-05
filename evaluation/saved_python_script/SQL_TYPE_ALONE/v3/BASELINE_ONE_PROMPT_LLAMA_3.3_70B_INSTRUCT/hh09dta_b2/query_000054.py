import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households whose "Age Interviewed" is greater than 60
    df_filtered = df_portad[df_portad['edad'] > 60]

    # Merge the filtered dataframe with the "ii_in" dataframe
    df_merged = pd.merge(df_filtered, df_in, on='folio')

    # Replace missing values with 0
    df_merged['in02a10'] = df_merged['in02a10'].fillna(0)

    # Group by "State" and calculate the average "Amount received directly Other Government Program"
    df_grouped = df_merged.groupby('ent')['in02a10'].mean().reset_index()

    return df_grouped