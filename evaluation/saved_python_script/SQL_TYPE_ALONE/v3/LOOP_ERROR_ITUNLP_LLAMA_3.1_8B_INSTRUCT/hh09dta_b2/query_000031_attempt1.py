import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_vlh = tables["ii_vlh"]

    # Merge the tables on 'folio'
    merged_df = pd.merge(df_portad, df_in, on='folio')
    merged_df = pd.merge(merged_df, df_vlh, on='folio')

    # Filter out rows with missing values in 'vlh18a'
    merged_df = merged_df.dropna(subset=['vlh18a'])

    # Calculate the average 'Total times entered rob house/business/parcel since 2005'
    avg_vlh18a = merged_df['vlh18a'].mean()

    # Filter out rows where the average 'Total times entered rob house/business/parcel since 2005' is greater than 0.05
    filtered_df = merged_df[merged_df['vlh18a'] > 0.05]

    # Group by 'ent' and calculate the average 'Age Interviewed' and count of households
    result_df = filtered_df.groupby('ent')[['edad']].mean().reset_index()
    result_df['count'] = filtered_df.groupby('ent')['folio'].count()

    # Sort the result by the average 'Total times entered rob house/business/parcel since 2005' in descending order
    result_df = result_df.sort_values(by='vlh18a', ascending=False)

    return result_df