import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Merge the two dataframes on 'folio'
    merged_df = pd.merge(df_portad, df_in, on='folio')

    # Filter out missing values in 'in02a10' and 'ent'
    filtered_df = merged_df[(merged_df['in02a10'].notna()) & (merged_df['ent'].notna())]

    # Group by 'ent' and find the maximum 'in02a10'
    max_in02a10 = filtered_df.groupby('ent')['in02a10'].max().reset_index()

    # Sort the values in descending order and get the top 5
    top_5 = max_in02a10.sort_values(by='in02a10', ascending=False).head(5)

    return top_5