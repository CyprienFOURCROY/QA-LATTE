import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_inr"]
    df_ah = tables["ii_ah"]

    # Filter households whose "Result Interview" is 20 and whose "Last 12 months HHM produce/sell dairy food" is "Yes"
    filtered_df = df_in[(df_in["inr02a"] == 1) & (df_portad["rel"] == 20)]

    # Filter households for which the answer to "HHM owns living house?" is "Yes"
    filtered_df = filtered_df.merge(df_ah, on="folio", suffixes=("", "_ah"))
    filtered_df = filtered_df[(filtered_df["ah03a"] == 1)]

    # Group by "State" and calculate the average "Age Interviewed" and count of households
    grouped_df = filtered_df.groupby("ent")["edad"].agg(["mean", "count"]).reset_index()

    # Filter groups with at least 5 households
    grouped_df = grouped_df[grouped_df["count"] >= 5]

    # Sort by average "Age Interviewed" in descending order and select the top 5
    grouped_df = grouped_df.sort_values(by="mean", ascending=False).head(5)

    # Select the required columns
    result_df = grouped_df[["ent", "mean", "count"]]

    return result_df