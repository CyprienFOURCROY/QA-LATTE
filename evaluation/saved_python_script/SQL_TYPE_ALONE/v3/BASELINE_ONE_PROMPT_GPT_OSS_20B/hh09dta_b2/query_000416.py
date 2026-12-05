import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    # Select households where the head (ls == 1) answered "No" for motor vehicle ownership
    df_hhm_no = df_ah[(df_ah["ls"] == 1) & (df_ah["ah03d"] == 3)]
    # Get unique household IDs
    households = df_hhm_no["folio"].unique()
    # Filter portad for these households
    df_filtered = df_portad[df_portad["folio"].isin(households)]
    # Aggregate by state
    agg = (
        df_filtered.groupby("ent")
        .agg(average_age=("edad", "mean"), household_count=("folio", "nunique"))
        .reset_index()
    )
    # Keep states with average age > 35
    agg = agg[agg["average_age"] > 35]
    # Get top 5 states by average age
    agg = agg.sort_values("average_age", ascending=False).head(5)
    return agg