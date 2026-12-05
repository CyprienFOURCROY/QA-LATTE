import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df = df_portad.merge(df_vlh, on="folio", how="inner")
    result = (
        df.groupby("ent")
        .agg(average_vlh18=("vlh18", "mean"), household_count=("vlh18", "count"))
        .reset_index()
    )
    result = result[result["average_vlh18"] > 0]
    result = result.sort_values("average_vlh18", ascending=False).head(5)
    return result[["ent", "average_vlh18", "household_count"]]