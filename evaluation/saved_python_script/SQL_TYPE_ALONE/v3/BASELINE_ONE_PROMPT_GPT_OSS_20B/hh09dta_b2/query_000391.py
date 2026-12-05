import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]
    # Filter households where HHM owns motor vehicle (Yes = 1)
    df_ah_filtered = df_ah[df_ah["ah03d"] == 1]
    # Merge with household info to get state and age
    df_merged = pd.merge(
        df_ah_filtered,
        df_portad[["folio", "ent", "edad"]],
        on="folio",
        how="inner"
    )
    # Group by state, compute average age and count of households
    group = (
        df_merged.groupby("ent")
        .agg(average_age=("edad", "mean"), count=("folio", "nunique"))
        .reset_index()
    )
    # Filter states with at least 3 households and average age > 40
    group = group[(group["count"] >= 3) & (group["average_age"] > 40)]
    # Get top 5 states by average age
    result = group.sort_values("average_age", ascending=False).head(5)
    return result[["ent", "average_age", "count"]]