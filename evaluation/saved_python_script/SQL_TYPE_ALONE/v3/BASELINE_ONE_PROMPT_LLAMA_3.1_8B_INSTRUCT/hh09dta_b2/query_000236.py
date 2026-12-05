import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_vlh = tables["ii_vlh"]
    df_se = tables["ii_se"]

    # Filter households whose "Last 12 months HHM produce/sell dairy food" is "Yes"
    df_dairy = df_in[df_in["inr02a"] == 1]

    # Merge with portad table to get state
    df_dairy = pd.merge(df_dairy, df_portad, on="folio")

    # Merge with vlh table to get total times entered rob house/business/parcel since 2005
    df_dairy = pd.merge(df_dairy, df_vlh, on="folio")

    # Merge with se table to get total times entered rob house/business/parcel since 2005
    df_dairy = pd.merge(df_dairy, df_se, on="folio")

    # Filter out missing values
    df_dairy = df_dairy.dropna(subset=["vlh18a"])

    # Group by state and calculate average total times entered rob house/business/parcel since 2005
    df_grouped = df_dairy.groupby("ent")["vlh18a"].mean().reset_index()

    # Filter to get top 5 states with at least 15 households
    df_top_states = df_grouped[df_grouped["vlh18a"].notna()][df_grouped["ent"].value_counts() >= 15].nlargest(5, "vlh18a")

    # Calculate average total times entered rob house/business/parcel since 2005 for each state
    df_top_states["average"] = df_top_states["vlh18a"] / df_top_states["ent"].value_counts().loc[df_top_states["ent"]].values

    # Return the result
    return df_top_states[["ent", "average"]]