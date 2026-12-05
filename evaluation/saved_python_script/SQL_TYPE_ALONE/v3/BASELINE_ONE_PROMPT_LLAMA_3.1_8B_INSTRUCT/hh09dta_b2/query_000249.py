import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_su = tables["ii_su"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Filter households where "Feel safe at home?" is "Very safe" or "Safe"
    safe_households = df_vlh[(df_vlh["vlh04"] == 1) | (df_vlh["vlh04"] == 2)]

    # Merge safe households with other tables
    merged_df = pd.merge(safe_households, df_portad, on="folio")
    merged_df = pd.merge(merged_df, df_su, on="folio")
    merged_df = pd.merge(merged_df, df_in, on="folio")
    merged_df = pd.merge(merged_df, df_ah, on="folio")

    # Calculate total times entered rob house/business/parcel since 2005
    merged_df["vlh18a"] = merged_df["vlh18a"].fillna(0)
    merged_df["vlh18"] = merged_df["vlh18"].fillna(0)
    merged_df["total_times_entered"] = merged_df["vlh18"] + merged_df["vlh18a"]

    # Group by "State" and calculate average total times entered
    state_avg = merged_df.groupby("ent")["total_times_entered"].mean().reset_index()

    # Sort by average and select top 5
    state_avg = state_avg.sort_values(by="total_times_entered", ascending=False).head(5)

    return state_avg