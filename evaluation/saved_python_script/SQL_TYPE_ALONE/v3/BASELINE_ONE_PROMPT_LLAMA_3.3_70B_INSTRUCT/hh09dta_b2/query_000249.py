import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_vlh = tables["ii_vlh"]
    df_inr = tables["ii_inr"]

    # Filter households where the answer to "Feel safe at home?" is "Very safe" or "Safe"
    safe_households = df_vlh[(df_vlh['vlh04'] == 1) | (df_vlh['vlh04'] == 2)]

    # Merge the two dataframes on 'folio'
    merged_df = pd.merge(safe_households, df_inr, on='folio')

    # Replace missing values with 0
    merged_df['vlh18a'] = merged_df['vlh18a'].fillna(0)

    # Group by 'ent' and calculate the average of 'vlh18a'
    avg_vlh18a = merged_df.groupby('ent')['vlh18a'].mean().reset_index()

    # Sort the values in descending order and get the top 5
    top_5 = avg_vlh18a.sort_values(by='vlh18a', ascending=False).head(5)

    return top_5