import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_inr = tables["ii_inr"]
    df_portad = tables["ii_portad"]
    # Filter households that produce/sell meat in last 12 months
    df_meat = df_inr[df_inr["inr02c"] == 1]
    # Merge with portad to get state and age
    df_merged = df_meat.merge(df_portad[["folio", "ent", "edad"]], on="folio", how="inner")
    # Group by state
    agg = (
        df_merged.groupby("ent")
        .agg(average_age=("edad", "mean"), count=("folio", "size"))
        .reset_index()
    )
    # Keep states with at least 5 households
    agg = agg[agg["count"] >= 5]
    # Sort by average age descending and take top 5
    result = agg.sort_values("average_age", ascending=False).head(5)
    # Rename columns for clarity
    result = result.rename(columns={"ent": "State"})
    return result[["State", "average_age", "count"]]