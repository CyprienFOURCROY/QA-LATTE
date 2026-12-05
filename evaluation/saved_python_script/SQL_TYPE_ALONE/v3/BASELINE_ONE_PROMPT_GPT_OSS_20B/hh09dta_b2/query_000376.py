import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    
    # Merge on household ID and individual ID
    df = df_ah.merge(df_portad, on=["folio", "ls"], how="inner")
    
    # Filter households where HHM owns motor vehicle (Yes = 1)
    df_yes = df[df["ah03d"] == 1]
    
    # Group by state and household, compute mean age per household
    df_group = (
        df_yes
        .groupby(["ent", "folio"], as_index=False)
        .agg(avg_age=("edad", "mean"))
    )
    
    # Aggregate by state: count households and mean of avg_age
    df_state = (
        df_group
        .groupby("ent", as_index=False)
        .agg(
            household_count=("folio", "nunique"),
            average_age=("avg_age", "mean")
        )
    )
    
    # Filter states with at least 2 households and average age > 30
    df_filtered = df_state[
        (df_state["household_count"] >= 2) &
        (df_state["average_age"] > 30)
    ]
    
    # Sort by average age descending and take top 10
    result = (
        df_filtered
        .sort_values("average_age", ascending=False)
        .head(10)
        .reset_index(drop=True)
    )
    
    # Rename columns for clarity
    result = result.rename(columns={
        "ent": "State",
        "average_age": "Average Age",
        "household_count": "Household Count"
    })
    
    return result