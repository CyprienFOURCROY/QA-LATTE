import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_ah = tables["ii_ah"]

    # Filter households for which the answer to "Value electronic device?" is "Yes" and whose "Value electronic device" is greater than 0
    filtered_df = df_su[(df_su["ah04e_1"] == 1) & (df_su["ah04e_2"] > 0)]

    # Merge with ii_ah table to get the "State" column
    merged_df = pd.merge(filtered_df, df_ah, on="folio")

    # Group by "State" and calculate the average "Value electronic device"
    grouped_df = merged_df.groupby("ent")["ah04e_2"].mean().reset_index()

    # Filter groups with at least 3 households and average "Value electronic device" greater than 1000
    filtered_groups = grouped_df[grouped_df["ah04e_2"] > 1000].groupby("ent").filter(lambda x: len(x) >= 3)

    # Sort the groups by average "Value electronic device" in descending order
    sorted_groups = filtered_groups.sort_values("ah04e_2", ascending=False)

    # Get the top 10 groups
    top_groups = sorted_groups.nlargest(10, "ah04e_2")

    # Calculate the average "Value electronic device" for each group
    top_groups["average_value"] = top_groups["ah04e_2"]

    # Return the result
    return top_groups[["ent", "average_value", "ah04e_2"]]