import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Merge the dataframes on 'folio'
    merged_df = pd.merge(df_portad, df_in, on='folio')
    merged_df = pd.merge(merged_df, df_ah, on='folio')

    # Replace missing values with 0
    merged_df['ah04e_2'] = merged_df['ah04e_2'].fillna(0)

    # Group by 'ent' and calculate the average 'ah04e_2'
    avg_ah04e2 = merged_df.groupby('ent')['ah04e_2'].mean().reset_index()

    # Sort the result in descending order
    avg_ah04e2 = avg_ah04e2.sort_values(by='ah04e_2', ascending=False)

    return avg_ah04e2