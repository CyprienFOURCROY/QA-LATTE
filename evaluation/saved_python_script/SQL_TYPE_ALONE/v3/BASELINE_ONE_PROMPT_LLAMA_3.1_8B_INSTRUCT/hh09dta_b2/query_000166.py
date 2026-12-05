import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_vlh = tables["ii_vlh"]

    # Filter households whose "HHM decide money selling: dairy food" is "The respondent" and 
    # for which the answer to "Do you know family/friend who has been robbed house/business in the last 5 years?" is "Yes"
    filtered_df = df_in[(df_in["inr05a_1"] == 1) & (df_in["vlh08a"] == 1)]

    # Merge the filtered dataframe with the portad and vlh tables
    merged_df = pd.merge(filtered_df, df_portad, on="folio")
    merged_df = pd.merge(merged_df, df_vlh, on="folio")

    # Group by "State" and calculate the average "Age Interviewed" for each group
    grouped_df = merged_df.groupby("ent")["edad"].mean().reset_index()

    # Filter groups with at least 2 households
    filtered_groups = grouped_df[grouped_df["edad"] >= 2]

    # Sort the groups by average "Age Interviewed" in descending order and select the top 5
    top_groups = filtered_groups.nlargest(5, "edad")

    # Create a new dataframe with the average "Age Interviewed" and the number of households for each group
    result_df = pd.DataFrame({
        "State": top_groups["ent"],
        "average_age": top_groups["edad"],
        "number_of_households": filtered_groups["edad"].count()
    })

    return result_df