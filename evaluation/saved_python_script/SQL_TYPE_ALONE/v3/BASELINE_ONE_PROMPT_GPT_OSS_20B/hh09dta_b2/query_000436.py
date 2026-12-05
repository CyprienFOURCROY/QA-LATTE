import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df = df_se[df_se["se01d"] == 1].merge(df_portad, on="folio", how="inner")
    grouped = df.groupby("ent").agg(
        average_age=("edad", "mean"),
        count=("folio", "size")
    ).reset_index()
    filtered = grouped[(grouped["average_age"] > 45) & (grouped["count"] >= 10)]
    top5 = filtered.sort_values("average_age", ascending=False).head(5)
    top5 = top5.rename(columns={"ent": "State"})
    return top5[["State", "average_age", "count"]]