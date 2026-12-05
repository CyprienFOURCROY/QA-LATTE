import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_vlh = tables["ii_vlh"]
    df_portad = tables["ii_portad"]
    # Filter households where the answer is "Yes" (value 1)
    df_filtered = df_vlh[df_vlh["vlh08a"] == 1]
    # Merge with portad to get state and age
    df_merged = df_filtered.merge(df_portad, on="folio", how="inner")
    # Group by state (ent)
    grouped = (
        df_merged.groupby("ent")
        .agg(
            HouseholdCount=("folio", "nunique"),
            AverageAge=("edad", "mean")
        )
        .reset_index()
    )
    # Filter average age > 40
    grouped = grouped[grouped["AverageAge"] > 40]
    # Sort by HouseholdCount descending and take top 5
    result = grouped.sort_values("HouseholdCount", ascending=False).head(5)
    # Rename columns for clarity
    result = result.rename(columns={"ent": "State"})
    return result[["State", "HouseholdCount", "AverageAge"]]