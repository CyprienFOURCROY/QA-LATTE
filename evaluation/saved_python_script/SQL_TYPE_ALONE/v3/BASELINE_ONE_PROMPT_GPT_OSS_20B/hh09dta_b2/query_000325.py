import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_vlh = tables["ii_vlh"]
    df_se = tables["ii_se"]
    df = df_portad.merge(df_inr, on="folio", how="inner")\
                  .merge(df_vlh, on="folio", how="inner")\
                  .merge(df_se, on="folio", how="inner")
    df_filtered = df[(df["vlh04"].isin([3, 4])) & (df["se01a"] == 1)]
    df_sorted = df_filtered.sort_values(by="edad", ascending=False)
    result = df_sorted.head(9)
    return result