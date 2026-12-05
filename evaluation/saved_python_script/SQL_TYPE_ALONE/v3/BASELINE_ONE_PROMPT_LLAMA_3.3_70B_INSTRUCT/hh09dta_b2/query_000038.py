import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_su = tables["ii_su"]

    # Merge the dataframes
    merged_df = pd.merge(df_portad, df_in, on='folio')
    merged_df = pd.merge(merged_df, df_su, on='folio')

    # Filter the data
    filtered_df = merged_df[(merged_df['inr02a'] == 1) & (merged_df['su021'] == 1)]

    # Calculate the average expense in tractor rental
    avg_expense = filtered_df['su235'].mean(skipna=True)

    # Filter the data again
    filtered_df = filtered_df[filtered_df['su235'] > avg_expense]

    # Calculate the average age
    avg_age = filtered_df['edad'].mean(skipna=True)

    return pd.DataFrame({"average_age": [avg_age]})