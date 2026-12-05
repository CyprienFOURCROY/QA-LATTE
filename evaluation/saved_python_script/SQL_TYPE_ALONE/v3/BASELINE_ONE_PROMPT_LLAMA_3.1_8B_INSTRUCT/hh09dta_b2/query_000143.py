import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_se = tables["ii_se"]

    # Filter households whose "HHM use a plot/land for showing/farming/vegetable" is "Yes" and whose "Last 5 years HH: lost viv/neg natural disaster" is "Yes"
    filtered_df = df_su[(df_su["su01"] == 1) & (df_su["se01d"] == 1)]

    # Merge the filtered households with the portad table
    merged_df = pd.merge(filtered_df, df_portad, on="folio")

    # Group the merged table by "State" and calculate the average "Age Interviewed" and the number of households
    grouped_df = merged_df.groupby("ent").agg({"edad": "mean", "folio": "count"}).reset_index()

    # Rename the columns
    grouped_df = grouped_df.rename(columns={"edad": "average_age", "folio": "count"})

    # Calculate the average "Age Interviewed" over all households
    avg_age_all = merged_df["edad"].mean()

    # Filter the grouped table to include only those whose average "Age Interviewed" is greater than the average "Age Interviewed" (computed over all these households)
    filtered_grouped_df = grouped_df[grouped_df["average_age"] > avg_age_all]

    # Sort the filtered grouped table by the average "Age Interviewed" in descending order
    sorted_df = filtered_grouped_df.sort_values(by="average_age", ascending=False)

    return sorted_df