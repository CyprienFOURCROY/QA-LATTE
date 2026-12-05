import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # Filter households where "Feel safe at home?" is "Unsafe" or "Very unsafe"
    unsafe_households = df_vlh[(df_vlh["vlh04"] == 3) | (df_vlh["vlh04"] == 4)]

    # Merge with ii_portad to get "State" values
    merged_df = pd.merge(unsafe_households, df_portad, on="folio")

    # Group by "State" and count the number of households
    state_counts = merged_df.groupby("ent").size().reset_index(name="count")

    # Filter the top 5 "State" values with the highest number of households
    top_states = state_counts.nlargest(5, "count")

    # Merge with the original merged DataFrame to get the maximum "Total times entered rob house/business/parcel"
    max_rob_times = pd.merge(top_states, merged_df, on=["folio", "ent"])

    # Group by "State" and get the maximum "Total times entered rob house/business/parcel"
    max_rob_times = max_rob_times.groupby("ent")["vlh18"].max().reset_index()

    # Merge with the top 5 "State" values
    result = pd.merge(max_rob_times, top_states, on="ent")

    return result