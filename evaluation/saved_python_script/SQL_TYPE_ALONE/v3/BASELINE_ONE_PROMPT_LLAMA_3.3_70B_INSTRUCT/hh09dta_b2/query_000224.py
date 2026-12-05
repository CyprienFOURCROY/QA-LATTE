import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # Merge the two dataframes on 'folio'
    merged_df = pd.merge(df_portad, df_vlh, on='folio')

    # Filter the merged dataframe to include only households with "Number of times robbed in HH" greater than 0
    filtered_df = merged_df[merged_df['vlh13'] > 0]

    # Group the filtered dataframe by 'ent' (State) and calculate the average "Number of times robbed in HH"
    grouped_df = filtered_df.groupby('ent')['vlh13'].mean().reset_index()

    # Sort the grouped dataframe in descending order by the average "Number of times robbed in HH" and select the top 3
    top_3_df = grouped_df.sort_values(by='vlh13', ascending=False).head(3)

    return top_3_df