import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_inr = tables["ii_inr"]
    df_portad = tables["ii_portad"]
    
    # Filter households where HHM produce/sell dairy food is Yes (value 1)
    df_yes = df_inr[df_inr["inr02a"] == 1]
    
    # Compute average quantity sold: dairy products per household (folio)
    household_avg = (
        df_yes.groupby("folio")["inr03a"]
        .mean()
        .reset_index(name="avg_qty")
    )
    
    # Merge with portad to get state (ent) for each household
    merged = household_avg.merge(
        df_portad[["folio", "ent"]].drop_duplicates(),
        on="folio",
        how="left"
    )
    
    # Aggregate by state: average of household averages and count of households
    state_stats = (
        merged.groupby("ent")
        .agg(
            average_quantity=("avg_qty", "mean"),
            count=("folio", "nunique")
        )
        .reset_index()
    )
    
    # Filter states with at least 5 households and average > 0
    state_stats = state_stats[
        (state_stats["count"] >= 5) & (state_stats["average_quantity"] > 0)
    ]
    
    # Sort from highest to lowest average quantity
    state_stats = state_stats.sort_values(
        "average_quantity",
        ascending=False
    ).reset_index(drop=True)
    
    return state_stats[['ent', 'average_quantity', 'count']]