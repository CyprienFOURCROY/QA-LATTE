import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_inr = tables["ii_inr"]
    df_in = tables["ii_in"]
    df_portad = tables["ii_portad"]

    # Merge the dataframes on 'folio'
    merged_df = pd.merge(df_inr, df_in, on='folio')
    merged_df = pd.merge(merged_df, df_portad, on='folio')

    # Filter the households whose "Last 12 months HHM produce/sell dairy food" is "Yes"
    filtered_df = merged_df[merged_df['inr02a'] == 1]

    # Replace missing values with 0
    filtered_df['in02a10'] = filtered_df['in02a10'].fillna(0)

    # Group by 'ent' and calculate the average of 'in02a10'
    avg_in02a10 = filtered_df.groupby('ent')['in02a10'].mean().reset_index()

    # Get the top 2 'ent' values with the highest average
    top_2_ent = avg_in02a10.nlargest(2, 'in02a10')

    return top_2_ent