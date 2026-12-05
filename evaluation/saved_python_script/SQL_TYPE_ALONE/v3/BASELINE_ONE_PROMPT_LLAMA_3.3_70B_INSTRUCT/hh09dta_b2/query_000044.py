import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Merge the two dataframes on 'folio'
    merged_df = pd.merge(df_portad, df_ah, on='folio')

    # Filter out missing values in 'ah04a_2' and 'ent'
    filtered_df = merged_df[(merged_df['ah04a_2'].notna()) & (merged_df['ent'].notna())]

    # Group by 'ent' and find the maximum 'ah04a_2'
    max_values = filtered_df.groupby('ent')['ah04a_2'].max().reset_index()

    # Sort the values in descending order and select the top 5
    top_5 = max_values.sort_values(by='ah04a_2', ascending=False).head(5)

    return top_5