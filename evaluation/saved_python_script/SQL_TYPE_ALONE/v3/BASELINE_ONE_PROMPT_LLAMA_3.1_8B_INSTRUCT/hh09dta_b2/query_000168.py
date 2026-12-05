import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households for which the answer to "Feel safe at home?" is "Very safe" or "Safe" 
    # and whose "Last 12 months HHM produce/sell dairy food" is "Yes"
    filtered_df = df_in[(df_in["inr02a"] == 1) & (df_in["vlh04"].isin([1, 2]))]

    # Merge the filtered households with the households table
    merged_df = pd.merge(filtered_df, df_portad, on="folio")

    # Group the merged households by "State" and count the number of households
    grouped_df = merged_df.groupby("ent").size().reset_index(name="count")

    # Sort the grouped households by count in descending order and select the top 5
    top_5_df = grouped_df.sort_values(by="count", ascending=False).head(5)

    # Group the top 5 households by "State" and calculate the average "Age Interviewed"
    avg_age_df = merged_df.groupby("ent")["edad"].mean().reset_index()

    # Merge the top 5 households with the average age households
    result_df = pd.merge(top_5_df, avg_age_df, on="ent")

    return result_df