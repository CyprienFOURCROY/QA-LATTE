import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    # Filter households with lost viv/neg natural disaster = Yes (value 1)
    df_filtered = df_se[df_se["se01d"] == 1]
    # Merge with portad to get state and age
    df_merged = df_filtered.merge(df_portad[["folio", "ent", "edad"]], on="folio", how="inner")
    # Group by state, compute count and average age
    agg = df_merged.groupby("ent").agg(
        count=("folio", "nunique"),
        average_age=("edad", "mean")
    ).reset_index()
    # Keep states with at least 5 households
    agg = agg[agg["count"] >= 5]
    # Sort by average_age descending and take top 3
    result = agg.sort_values("average_age", ascending=False).head(3)
    # Rename columns for clarity
    result = result.rename(columns={"ent": "State", "average_age": "Average_Age", "count": "Household_Count"})
    return result.reset_index(drop=True)