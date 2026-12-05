import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_nna = tables["ii_nna"]
    df_se = tables["ii_se"]

    # Filter households whose "Individual ID" is "01" and whose "Last 5 years HH: lost viv/neg natural disaster" is "Yes" and whose "HHM owns/shares non-ag business" is "Yes"
    filtered_df = df_portad[df_portad["ls"] == "01"]
    filtered_df = filtered_df[df_se["se01d"] == 1]
    filtered_df = filtered_df[df_nna["nna01"] == 1]

    # Group by "State" and count the number of households
    grouped_df = filtered_df.groupby("ent").size().reset_index(name="count")

    # Sort the groups by count in descending order and select the top 5
    top_5_groups = grouped_df.nlargest(5, "count")

    # For each group, calculate the average "Age Interviewed"
    top_5_groups["average_age"] = filtered_df[filtered_df["ent"].isin(top_5_groups["ent"])].groupby("ent")["edad"].mean()

    return top_5_groups