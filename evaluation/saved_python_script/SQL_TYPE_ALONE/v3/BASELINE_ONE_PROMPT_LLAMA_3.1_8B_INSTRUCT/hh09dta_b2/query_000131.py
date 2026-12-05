import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_ah = tables["ii_ah"]

    # Filter households for which the answer to "Value electronic device?" is "Yes" and whose "Value electronic device" is greater than 0
    filtered_df = df_ah[
        (df_ah["ah04e_1"] == 1) & (df_ah["ah04e_2"] > 0)
    ]

    # Merge with ii_portad to get the "State" column
    merged_df = pd.merge(filtered_df, df_portad, on="folio")

    # Group by "State" and calculate the average "Value electronic device"
    grouped_df = merged_df.groupby("ent")["ah04e_2"].mean().reset_index()

    # Filter groups with at least 3 households and average "Value electronic device" greater than 1000
    filtered_groups = grouped_df[
        (grouped_df["ah04e_2"] > 1000) & (grouped_df["ah04e_2"].count() >= 3)
    ]

    # Sort by average "Value electronic device" in descending order and select the top 10 groups
    top_groups = filtered_groups.nlargest(10, "ah04e_2")

    # Group by "State" and calculate the average "Value electronic device" for each group
    result_df = top_groups.groupby("ent")["ah04e_2"].mean().reset_index()

    # Rename columns
    result_df = result_df.rename(columns={"ent": "State", "ah04e_2": "Average Value Electronic Device"})

    # Add the number of households for each group
    result_df["Number of Households"] = top_groups.groupby("ent")["ah04e_2"].count()

    return result_df