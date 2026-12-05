import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_su = tables["ii_su"]

    # Filter households whose "Last 12 months HHM produce/sell dairy food" is "Yes" and whose "HHM use a plot/land for showing/farming/vegetable" is "Yes"
    filtered_df = df_in[(df_in["inr02a"] == 1) & (df_su["su01"] == 1)]

    # Merge the filtered households with the portad table
    merged_df = pd.merge(filtered_df, df_portad, on="folio")

    # Group by "State" and calculate the average "Age Interviewed" and the number of households
    grouped_df = merged_df.groupby("ent").agg({"edad": "mean", "folio": "count"}).reset_index()

    # Rename the columns
    grouped_df = grouped_df.rename(columns={"edad": "average_age", "folio": "number_of_households"})

    # Filter out groups with 0 households
    filtered_df = grouped_df[grouped_df["number_of_households"] > 0]

    # Sort the groups by average age in descending order
    sorted_df = filtered_df.sort_values(by="average_age", ascending=False)

    return sorted_df