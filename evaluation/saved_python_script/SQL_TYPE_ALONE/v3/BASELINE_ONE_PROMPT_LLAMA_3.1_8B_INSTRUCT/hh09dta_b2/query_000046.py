import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households for which the answer to "Feel safe at home?" is "Unsafe" or "Very unsafe" and whose "Last 12 months money owed credit/loans" is "Value".
    filtered_df = df_portad[(df_portad["vlh04"] == 3) | (df_portad["vlh04"] == 4) & (df_portad["crh02_1"] == 1)]

    # Group by "State" and calculate the average "Age Interviewed" for each group.
    grouped_df = filtered_df.groupby("ent")["edad"].mean().reset_index()

    # Sort the groups by average "Age Interviewed" in descending order and select the top 10.
    sorted_df = grouped_df.sort_values(by="edad", ascending=False).head(10)

    return sorted_df