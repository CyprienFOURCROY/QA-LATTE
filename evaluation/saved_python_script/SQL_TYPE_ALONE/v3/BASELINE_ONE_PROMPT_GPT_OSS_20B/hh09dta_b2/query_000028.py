import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]
    df_portad = tables["ii_portad"]
    
    # Filter households where HHM owns motor vehicle? == No (3)
    df_ah_no_vehicle = df_ah[df_ah["ah03d"] == 3]
    
    # Merge with in table to get amount received directly Other Government Program
    df_merged = df_ah_no_vehicle.merge(
        df_in[["folio", "in02a10"]],
        on="folio",
        how="inner"
    )
    
    # Keep only households with amount > 0
    df_filtered = df_merged[df_merged["in02a10"] > 0]
    
    # Merge with portad to get age and state
    df_final = df_filtered.merge(
        df_portad[["folio", "ls", "edad", "ent"]],
        on=["folio", "ls"],
        how="inner"
    )
    
    # Group by state to compute average age and household count
    df_group = (
        df_final.groupby("ent")
        .agg(average_age=("edad", "mean"), household_count=("folio", "nunique"))
        .reset_index()
    )
    
    # Minimum household count across states
    min_count = df_group["household_count"].min()
    
    # Filter states with at least the minimum count (all states in this case)
    df_filtered_states = df_group[df_group["household_count"] >= min_count]
    
    # Sort by average age descending and take top 5
    df_top5 = (
        df_filtered_states.sort_values("average_age", ascending=False)
        .head(5)
        .reset_index(drop=True)
    )
    
    return df_top5[["ent", "average_age", "household_count"]]