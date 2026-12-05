import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    # Filter households where "Last 5 years HH: lost viv/neg natural disaster" is Yes (value 1)
    df_filtered = df_se[df_se["se01d"] == 1]
    # Merge with household info to get state and age
    df_merged = df_filtered.merge(df_portad[["folio", "ent", "edad"]], on="folio", how="inner")
    # Overall average age across all households (individuals)
    overall_avg_age = df_portad["edad"].mean()
    # Aggregate by state: average age and number of distinct households
    agg = (
        df_merged.groupby("ent")
        .agg(average_age=("edad", "mean"), household_count=("folio", "nunique"))
        .reset_index()
    )
    # Keep states with average age greater than overall average
    agg = agg[agg["average_age"] > overall_avg_age]
    # Sort by average age descending and take top 5
    agg = agg.sort_values("average_age", ascending=False).head(5)
    # Rename columns for clarity
    agg = agg.rename(columns={"ent": "State"})
    return agg[["State", "average_age", "household_count"]]