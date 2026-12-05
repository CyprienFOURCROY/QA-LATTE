import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    # Filter households with crh03_2 >= 5000
    df_filtered = df_crh[df_crh["crh03_2"] >= 5000.0]
    # Merge with portad to get state and age
    df_merged = df_filtered.merge(df_portad[["folio", "ent", "edad"]], on="folio", how="inner")
    # Group by state
    result = (
        df_merged.groupby("ent")
        .agg(count=("folio", "nunique"), average_age=("edad", "mean"))
        .reset_index()
    )
    # Keep only states with at least 5 households
    result = result[result["count"] >= 5]
    # Sort by average_age descending
    result = result.sort_values("average_age", ascending=False).reset_index(drop=True)
    return result