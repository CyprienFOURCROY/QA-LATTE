import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_portad = tables["ii_portad"]
    # Filter households with "Last 12 months money owed credit/loans" == Value (1)
    df_filtered = df_crh[df_crh["crh02_1"] == 1]
    # Merge with portad to get state and age
    df_merged = df_filtered.merge(df_portad[["folio", "ent", "edad"]], on="folio", how="inner")
    # Group by state
    agg = (
        df_merged.groupby("ent")
        .agg(average_age=("edad", "mean"), count=("folio", "size"))
        .reset_index()
    )
    # Keep states with at least 10 households
    agg = agg[agg["count"] >= 10]
    # Sort by average_age descending and take top 5
    result = agg.sort_values("average_age", ascending=False).head(5).reset_index(drop=True)
    return result