import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_inr = tables["ii_inr"]
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    
    # Filter households where last 12 months HHM produce/sell dairy food is Yes (value 1)
    df_filtered = df_inr[df_inr["inr02a"] == 1]
    
    # Merge with portad and ah tables on folio and ls
    df_merged = (
        df_filtered.merge(df_portad, on=["folio", "ls"], how="inner")
        .merge(df_ah, on=["folio", "ls"], how="inner")
    )
    
    # Group by state (ent) and compute required aggregates
    agg = (
        df_merged.groupby("ent")
        .agg(
            average_age=("edad", "mean"),
            max_value=("ah04a_2", "max"),
            count=("folio", "count")
        )
        .reset_index()
    )
    
    # Apply filters: max_value > 500000, average_age > 35, count >= 10
    result = agg[
        (agg["max_value"] > 500000) &
        (agg["average_age"] > 35) &
        (agg["count"] >= 10)
    ][["ent", "average_age", "max_value", "count"]]
    
    return result