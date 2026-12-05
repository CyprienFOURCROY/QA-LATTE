import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Merge ii_portad and ii_in on 'folio'
    df = pd.merge(df_portad, df_in, on='folio')

    # Merge the result with ii_ah on 'folio'
    df = pd.merge(df, df_ah, on='folio')

    # Replace missing values in 'ah04e_2' with 0
    df['ah04e_2'] = df['ah04e_2'].fillna(0)

    # Group by 'ent' and calculate the average of 'ah04e_2'
    df_grouped = df.groupby('ent')['ah04e_2'].mean().reset_index()

    # Sort the result by the average in descending order
    df_sorted = df_grouped.sort_values(by='ah04e_2', ascending=False)

    return df_sorted