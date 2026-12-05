import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]
    df_se = tables["ii_se"]
    df_in = tables["ii_inr"]

    # Filter households where "Feel safe at home?" is "Unsafe" or "Very unsafe" and "Last 12 months money owed credit/loans" is "Value"
    filtered_df = df_vlh[(df_vlh["vlh04"] == 3) | (df_vlh["vlh04"] == 4)].merge(df_crh, on="folio")
    filtered_df = filtered_df[filtered_df["crh02_1"] == 1]

    # Merge with "ii_portad" to get "Age Interviewed"
    filtered_df = filtered_df.merge(df_portad, on="folio")

    # Merge with "ii_inr" to get "State"
    filtered_df = filtered_df.merge(df_in, on="folio")

    # Filter households where "State" is not NaN
    filtered_df = filtered_df[~filtered_df["ent"].isna()]

    # Group by "State" and calculate average "Age Interviewed"
    avg_age_df = filtered_df.groupby("ent")["edad"].mean().reset_index()

    # Get the top 10 values of "State" with the highest average "Age Interviewed"
    top_10_states = avg_age_df.nlargest(10, "edad")

    return top_10_states