import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    grouped = (
        df_portad.groupby("ent")
        .agg(average_age=("edad", "mean"), household_count=("folio", "nunique"))
        .reset_index()
    )
    overall_mean = df_portad["edad"].mean()
    filtered = grouped[
        (grouped["household_count"] >= 50) & (grouped["average_age"] > overall_mean)
    ].sort_values("average_age", ascending=False)
    return filtered[["ent", "average_age", "household_count"]]