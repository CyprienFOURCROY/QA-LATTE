import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_portad = tables["ii_portad"]
    # Filter households where "How much money has the household paid in the last 12 months" is "Value" (code 1)
    df_filtered = df_crh[df_crh["crh03_1"] == 1]
    # Merge with portad to get state information
    df_merged = df_filtered.merge(df_portad[["folio", "ent"]], on="folio", how="inner")
    # Group by state, count households, compute average value paid
    agg = (
        df_merged.groupby("ent")
        .agg(count=("folio", "nunique"), average_value=("crh03_2", "mean"))
        .reset_index()
    )
    # Filter groups with at least 10 households and average > 0
    agg = agg[(agg["count"] >= 10) & (agg["average_value"] > 0)]
    # Sort by average_value descending
    agg = agg.sort_values("average_value", ascending=False).reset_index(drop=True)
    return agg