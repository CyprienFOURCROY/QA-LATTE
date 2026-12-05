import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_filtered = df_vlh[df_vlh["vlh04"].isin([1, 2])]
    df_merged = df_filtered.merge(df_portad[["folio", "ent", "edad"]], on="folio", how="inner")
    agg = (
        df_merged.groupby("ent")
        .agg(household_count=("folio", "nunique"), average_age=("edad", "mean"))
        .reset_index()
    )
    agg = agg[agg["household_count"] >= 3]
    agg = agg.sort_values("average_age", ascending=False).head(5)
    agg = agg.rename(columns={"ent": "State"})
    return agg[["State", "average_age", "household_count"]]