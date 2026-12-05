import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_inr"]

    # Filter households whose "HHM owns/shares non-ag business" is "Yes" and whose "Last 12 months HHM produce/sell dairy food" is "Yes"
    filtered_df = df_in[(df_in["inr02a"] == 1) & (df_in["inr02b"] == 1)]

    # Merge with ii_portad to get "Age Interviewed"
    merged_df = pd.merge(filtered_df, df_portad, on="folio")

    # Calculate average "Age Interviewed" over all these households
    avg_age_all = merged_df["edad"].mean()

    # Filter households whose "State" is not NaN
    filtered_df = merged_df[merged_df["ent"].notna()]

    # Group by "State" and calculate average "Age Interviewed"
    grouped_df = filtered_df.groupby("ent")["edad"].mean().reset_index()

    # Filter households whose average "Age Interviewed" is greater than the average "Age Interviewed" (computed over all these households)
    filtered_df = grouped_df[grouped_df["edad"] > avg_age_all]

    # Sort by average "Age Interviewed" in descending order and select the top 10
    sorted_df = filtered_df.sort_values(by="edad", ascending=False).head(10)

    return sorted_df