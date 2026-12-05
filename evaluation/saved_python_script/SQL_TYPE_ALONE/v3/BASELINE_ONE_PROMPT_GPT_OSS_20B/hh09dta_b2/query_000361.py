import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_vlh = tables["ii_vlh"]
    df_portad = tables["ii_portad"]
    df_filtered = df_vlh[df_vlh["vlh07c"] == 1]
    df_merged = pd.merge(df_filtered, df_portad, on="folio", how="inner")
    agg = df_merged.groupby("ent").agg(
        avg_robbed=("vlh13", "mean"),
        avg_age=("edad", "mean")
    ).reset_index()
    filtered = agg[(agg["avg_robbed"] > 0) & (agg["avg_age"] < 50)]
    result = filtered.sort_values("avg_robbed", ascending=False).head(5)
    return result