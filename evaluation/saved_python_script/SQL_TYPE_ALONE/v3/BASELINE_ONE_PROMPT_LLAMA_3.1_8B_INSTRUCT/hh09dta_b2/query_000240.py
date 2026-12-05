import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_ah = tables["ii_ah"]

    # Filter households for which the answer to "Feel safe at home?" is "Unsafe" or "Very unsafe" 
    # and for which the answer to "HHM owns electronic device?" is "Yes"
    filtered_df = df_vlh[(df_vlh["vlh04"] == 3) | (df_vlh["vlh04"] == 4)].copy()
    filtered_df = filtered_df[df_ah["ah03e"] == 1].copy()
    filtered_df = filtered_df.merge(df_portad, on="folio", how="left")

    # Filter out missing values for "Number of times robbed in HH"
    filtered_df = filtered_df[~filtered_df["vlh13"].isna()]

    # Group by "State" and calculate average "Number of times robbed in HH"
    avg_robbed = filtered_df.groupby("ent")["vlh13"].mean().reset_index()

    # Sort by average "Number of times robbed in HH" in descending order and select top 3
    avg_robbed = avg_robbed.sort_values(by="vlh13", ascending=False).head(3)

    return avg_robbed