import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_inr = tables["ii_inr"]

    # Merge the dataframes on 'folio'
    merged_df = pd.merge(df_portad, df_vlh, on='folio')
    merged_df = pd.merge(merged_df, df_inr, on='folio')

    # Filter the dataframe based on the conditions
    filtered_df = merged_df[(merged_df['vlh04'] <= 2) & (merged_df['inr02a'] == 1)]

    # Group the dataframe by 'ent' and calculate the count and average age
    grouped_df = filtered_df.groupby('ent').agg({'folio': 'count', 'edad': 'mean'}).reset_index()

    # Sort the dataframe by count in descending order and select the top 5
    top_5_df = grouped_df.sort_values(by='folio', ascending=False).head(5)

    # Rename the columns
    top_5_df = top_5_df.rename(columns={'ent': 'State', 'folio': 'Count', 'edad': 'Average Age Interviewed'})

    return top_5_df