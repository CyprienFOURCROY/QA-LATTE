import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households whose "State" is "Oaxaca" and whose "Last 12 months money owed credit/loans" is "Value" and for which the answer to "Last 12 months received Liconsa Milk?" is "No"
    filtered_df = df_portad[(df_portad['ent'] == 20) & (df_portad['crh02_1'] == 1) & (df_in['in03a'] == 3)]

    # Merge the filtered df with the ii_in table
    merged_df = pd.merge(filtered_df, df_in, on='folio')

    # Select the "Age Interviewed" column from the merged df
    age_df = merged_df[['edad']]

    # Find the 5 households with the lowest "Age Interviewed"
    lowest_age_df = age_df.nsmallest(5, 'edad')

    return lowest_age_df