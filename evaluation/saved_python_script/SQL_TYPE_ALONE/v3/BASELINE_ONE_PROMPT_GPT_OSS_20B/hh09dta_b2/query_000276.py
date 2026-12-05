import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    agg = (
        df_portad
        .groupby("ent")
        .agg(
            average_age=("edad", "mean"),
            household_count=("folio", "nunique")
        )
    )
    result = (
        agg
        .loc[agg["household_count"] >= 200]
        .sort_values("average_age", ascending=False)
        .head(5)
        .reset_index()
        .loc[:, ["ent", "average_age"]]
    )
    return result