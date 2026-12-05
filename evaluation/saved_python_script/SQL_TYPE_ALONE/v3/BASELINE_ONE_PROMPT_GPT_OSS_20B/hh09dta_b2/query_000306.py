import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    # Filter households that received Liconsa Milk (in03a == 1)
    df_filtered = df_in[df_in["in03a"] == 1]
    # Join with portad to get state and age
    df_joined = pd.merge(df_filtered, df_portad, on="folio", how="inner")
    # Group by state (ent) and compute average age and count
    agg = (
        df_joined.groupby("ent")
        .agg(average_age=("edad", "mean"), household_count=("folio", "count"))
        .reset_index()
    )
    # Filter states with average age > 35
    agg = agg[agg["average_age"] > 35]
    # Sort by average age descending and take top 5
    result = agg.sort_values("average_age", ascending=False).head(5)
    # Rename columns for clarity
    result = result.rename(columns={"ent": "State"})
    return result[["State", "average_age", "household_count"]]