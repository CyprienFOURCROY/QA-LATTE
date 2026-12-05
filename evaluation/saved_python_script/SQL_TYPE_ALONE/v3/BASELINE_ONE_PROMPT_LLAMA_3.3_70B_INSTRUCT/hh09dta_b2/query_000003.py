import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]
    df_inr = tables["ii_inr"]

    # Merge tables on 'folio' and 'ls'
    merged_df = pd.merge(df_portad, df_ah, on=['folio', 'ls'])
    merged_df = pd.merge(merged_df, df_nna, on='folio')
    merged_df = pd.merge(merged_df, df_inr, on=['folio', 'ls'])

    # Filter households whose "HHM owns/shares non-ag business" is "Yes" and whose "Last 12 months HHM produce/sell dairy food" is "Yes"
    filtered_df = merged_df[(merged_df['nna01'] == 1) & (merged_df['inr02a'] == 1)]

    # Calculate average "Age Interviewed" for each household
    avg_age = filtered_df.groupby('folio')['edad'].mean().reset_index()

    # Calculate overall average "Age Interviewed"
    overall_avg_age = avg_age['edad'].mean()

    # Filter households whose average "Age Interviewed" is greater than the overall average
    filtered_avg_age = avg_age[avg_age['edad'] > overall_avg_age]

    # Merge with original dataframe to get 'ent' column
    merged_filtered_df = pd.merge(filtered_avg_age, filtered_df, on='folio')

    # Group by 'ent' and calculate average "Age Interviewed"
    result = merged_filtered_df.groupby('ent')['edad'].mean().reset_index()

    # Get top 10 values of "State" with highest average "Age Interviewed"
    top_10 = result.nlargest(10, 'edad')[['ent', 'edad']]

    return top_10