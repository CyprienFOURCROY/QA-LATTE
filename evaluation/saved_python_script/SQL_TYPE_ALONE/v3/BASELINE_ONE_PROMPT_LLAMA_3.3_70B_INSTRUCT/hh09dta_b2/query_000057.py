import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_vlh = tables["ii_vlh"]
    df_nna = tables["ii_nna"]

    # Merge the dataframes on 'folio'
    merged_df = pd.merge(df_portad, df_nna, on='folio')
    merged_df = pd.merge(merged_df, df_vlh, on='folio')

    # Filter the dataframe based on the conditions
    filtered_df = merged_df[(merged_df['nna01'] == 1) & (merged_df['vlh18a'] > 0) & (merged_df['edad'] > df_portad['edad'].mean())]

    # Sort the dataframe by 'edad' in descending order and select the top 9 rows
    sorted_df = filtered_df.sort_values(by='edad', ascending=False).head(9)

    # Select the required columns
    result_df = sorted_df[['folio', 'edad', 'nna01', 'vlh18a']]

    return result_df