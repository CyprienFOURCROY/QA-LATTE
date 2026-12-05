import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]
    df_portad = tables["ii_portad"]

    # Merge the dataframes on 'folio' and 'ls'
    merged_df = pd.merge(df_portad, df_ah, on=['folio', 'ls'])
    merged_df = pd.merge(merged_df, df_in, on=['folio', 'ls'])

    # Filter the dataframe based on the conditions
    filtered_df = merged_df[(merged_df['ah03d1'] == 1) & (merged_df['in02a10'] > 0)]

    # Calculate the average 'Age Interviewed'
    avg_age = filtered_df['edad'].mean()

    return pd.DataFrame({"average_age": [avg_age]})