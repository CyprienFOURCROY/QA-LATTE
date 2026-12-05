import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df = df_portad.merge(df_vlh, on="folio", how="inner")
    df_filtered = df[(df["rel"] == 20) & (df["vlh04"].isin([3, 4]))]
    agg = (
        df_filtered.groupby("ent")
        .agg(average_age=("edad", "mean"), count=("folio", "count"))
        .reset_index()
    )
    agg = agg[agg["average_age"] > 35]
    agg = agg.sort_values("average_age", ascending=False).head(5)
    return agg