import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Filter households that own living house and produce/sell dairy food
    filtered_df = df_portad.merge(df_in, on="folio")
    filtered_df = filtered_df[(filtered_df["ah03a"] == 1) & (filtered_df["inr02a"] == 1)]

    # Compute average value of living house for households that produce/sell dairy food and own living house
    avg_value = filtered_df[filtered_df["ah04a_1"] == 1]["ah04a_2"].dropna().mean()

    # Filter households that own living house and produce/sell dairy food and have value of living house at least the average
    filtered_df = filtered_df[(filtered_df["ah04a_1"] == 1) & (filtered_df["ah04a_2"] >= avg_value)]

    # Select required columns
    result_df = filtered_df[["folio", "ah03a", "ah04a_2"]]

    return result_df