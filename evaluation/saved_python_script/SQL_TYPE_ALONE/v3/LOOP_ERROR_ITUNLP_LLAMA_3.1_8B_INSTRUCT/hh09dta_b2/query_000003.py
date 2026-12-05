import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_inr"]  # Corrected table name

    # Filter households whose "HHM owns/shares non-ag business" is "Yes" and whose "Last 12 months HHM produce/sell dairy food" is "Yes"
    filtered_df = df_in[(df_in["inr02a"] == 1) & (df_in["inr02b"] == 1)]

    # Merge the filtered households with the portad table
    merged_df = pd.merge(filtered_df, df_portad, on="folio")

    # Compute the average "Age Interviewed" over all these households
    avg_age = merged_df["edad"].mean()

    # Filter the merged dataframe to get households whose "State" is not NaN
    filtered_merged_df = merged_df[merged_df["ent"].notna()]

    # Group the filtered merged dataframe by "State" and compute the average "Age Interviewed" for each group
    grouped_df = filtered_merged_df.groupby("ent")["edad"].mean().reset_index()

    # Filter the grouped dataframe to get the top 10 values of "State" with the highest average "Age Interviewed"
    top_10_states = grouped_df.nlargest(10, "edad")

    # Compute the average "Age Interviewed" for each of the top 10 states
    top_10_states["average_age"] = top_10_states["edad"]

    return top_10_states