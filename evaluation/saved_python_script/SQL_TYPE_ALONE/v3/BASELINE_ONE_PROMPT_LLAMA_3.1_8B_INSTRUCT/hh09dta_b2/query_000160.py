import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_vlh = tables["ii_vlh"]

    # Filter households for which the answer to "Feel safe at home?" is "Very safe" or "Safe"
    safe_households = df_vlh[(df_vlh["vlh04"] == 1) | (df_vlh["vlh04"] == 2)]

    # Merge safe households with ii_ah table
    merged_df = pd.merge(safe_households, df_ah, on=["folio", "ls"])

    # Filter out missing values for "Value electronic device"
    merged_df = merged_df[~merged_df["ah04e_1"].isna()]

    # Group by "State" and calculate average "Value electronic device"
    state_avg_electronic_device = merged_df.groupby("ent")["ah04e_2"].mean().reset_index()

    # Sort by average "Value electronic device" in descending order and select top 10
    top_10_states = state_avg_electronic_device.sort_values("ah04e_2", ascending=False).head(10)

    return top_10_states