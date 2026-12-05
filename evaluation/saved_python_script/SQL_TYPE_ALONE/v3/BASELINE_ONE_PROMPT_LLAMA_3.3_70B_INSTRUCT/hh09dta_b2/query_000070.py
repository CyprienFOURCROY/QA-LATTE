import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # Merge the two dataframes on 'folio'
    merged_df = pd.merge(df_portad, df_vlh, on='folio')

    # Filter the dataframe for households that feel "Very safe" at home
    safe_df = merged_df[merged_df['vlh04'] == 1]

    # Group the dataframe by 'ent' (State) and calculate the average 'edad' (Age Interviewed)
    avg_age_df = safe_df.groupby('ent')['edad'].mean().reset_index()

    return avg_age_df