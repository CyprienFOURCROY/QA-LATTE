import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_vlh = tables["ii_vlh"]
    df_nna = tables["ii_nna"]

    # Merge the tables based on the 'folio' column
    merged_df = pd.merge(df_portad, df_in, on='folio')
    merged_df = pd.merge(merged_df, df_vlh, on='folio')
    merged_df = pd.merge(merged_df, df_nna, on='folio')

    # Filter the merged DataFrame to only include rows where 'vlh18a' is not missing
    merged_df = merged_df.dropna(subset=['vlh18a'])

    # Group the DataFrame by 'ent' and calculate the average 'vlh18a' and 'edad'
    grouped_df = merged_df.groupby('ent')[['vlh18a', 'edad']].mean().reset_index()

    # Filter the grouped DataFrame to only include rows where 'vlh18a' is greater than 0.05
    filtered_df = grouped_df[grouped_df['vlh18a'] > 0.05]

    # Sort the filtered DataFrame by 'vlh18a' in descending order
    sorted_df = filtered_df.sort_values(by='vlh18a', ascending=False)

    return sorted_df