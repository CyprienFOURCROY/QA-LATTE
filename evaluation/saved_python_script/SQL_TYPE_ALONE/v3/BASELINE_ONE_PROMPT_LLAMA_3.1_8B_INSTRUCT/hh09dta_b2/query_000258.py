import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households where "Feel safe at home?" is "Very safe" and "HHM decide money selling: meat" is "The respondent"
    filtered_df = df_portad.merge(df_in, on="folio", how="inner")
    filtered_df = filtered_df[(filtered_df["vlh04"] == 1) & (filtered_df["inr05c_1"] == 1)]

    # Group by "State" and calculate average "Age Interviewed"
    grouped_df = filtered_df.groupby("ent")["edad"].mean().reset_index()

    # Sort by average "Age Interviewed" in descending order and select the top 5
    sorted_df = grouped_df.sort_values("edad", ascending=False).head(5)

    return sorted_df