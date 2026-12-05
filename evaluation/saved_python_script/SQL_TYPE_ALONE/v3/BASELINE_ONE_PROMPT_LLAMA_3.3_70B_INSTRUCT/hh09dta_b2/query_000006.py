import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_in = tables["ii_in"]
    df_portad = tables["ii_portad"]

    # Filter households whose "Last 12 months money owed credit/loans" is "Value"
    df_filtered = df_in[df_in['in01a2_1'] == 1]

    # Merge the filtered dataframe with the portad dataframe
    df_merged = pd.merge(df_filtered, df_portad, on='folio')

    # Filter the merged dataframe to only include rows where "Last 12 months money value in pesos owed credit/loans" is not missing
    df_merged = df_merged.dropna(subset=['in01a2_2'])

    # Group the merged dataframe by "State" and calculate the average "Last 12 months money value in pesos owed credit/loans"
    df_grouped = df_merged.groupby('ent')['in01a2_2'].agg(['mean', 'count']).reset_index()

    # Filter the grouped dataframe to only include rows where the average "Last 12 months money value in pesos owed credit/loans" is greater than 10000
    df_filtered_grouped = df_grouped[df_grouped['mean'] > 10000]

    # Sort the filtered grouped dataframe by the average "Last 12 months money value in pesos owed credit/loans" in descending order and select the top 10
    df_top_10 = df_filtered_grouped.sort_values(by='mean', ascending=False).head(10)

    return df_top_10