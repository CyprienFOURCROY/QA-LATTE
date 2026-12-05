import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_in = tables["ii_in"]
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    
    # Filter households where pension received (Value in pesos)
    df_in_filtered = df_in[df_in["in01e_1"] == 1]
    
    # Merge with household info to get state
    df = df_in_filtered.merge(df_portad[["folio", "ent"]], on="folio", how="inner")
    
    # Merge with asset values
    df = df.merge(df_ah[["folio", "ah04e_2"]], on="folio", how="inner")
    
    # Compute mean Value electronic device per household
    household_mean = (
        df.groupby("folio")["ah04e_2"]
        .mean()
        .reset_index(name="household_mean")
    )
    
    # Attach state to each household
    household_mean = household_mean.merge(df_portad[["folio", "ent"]], on="folio", how="left")
    
    # Aggregate by state
    state_stats = (
        household_mean.groupby("ent")
        .agg(
            average_value_electronic_device=("household_mean", "mean"),
            count_households=("household_mean", lambda x: x.notna().sum()),
        )
        .reset_index()
    )
    
    # Filter states with average > 500 and at least 5 households with recorded value
    state_stats = state_stats[
        (state_stats["average_value_electronic_device"] > 500)
        & (state_stats["count_households"] >= 5)
    ]
    
    # Sort by average descending and take top 5
    result = state_stats.sort_values(
        "average_value_electronic_device", ascending=False
    ).head(5)
    
    return result[["ent", "average_value_electronic_device", "count_households"]]