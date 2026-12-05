import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Filter households for which the answer to "Value electronic device?" is "Yes"
    df_ah_filtered = df_ah[(df_ah["ah04e_1"] == 1) & (~df_ah["ah04e_1"].isnull())]

    # Merge the filtered households with the ii_in table
    df_merged = pd.merge(df_ah_filtered, df_in, on="folio")

    # Group by "State" and calculate the average "Value electronic device" for each group
    df_grouped = df_merged.groupby("ent")["ah04e_2"].mean().reset_index()

    # Filter groups with at least 10 households
    df_filtered = df_grouped[df_grouped["ent"].value_counts()[df_grouped["ent"]] >= 10]

    # Sort the groups by average "Value electronic device" in descending order
    df_sorted = df_filtered.sort_values("ah04e_2", ascending=False)

    # Select the top 5 groups
    df_top_5 = df_sorted.nlargest(5, "ah04e_2")

    # Calculate the number of households for each group
    df_top_5["count"] = df_top_5["ent"].value_counts()[df_top_5["ent"]]

    return df_top_5[["ent", "ah04e_2", "count"]]