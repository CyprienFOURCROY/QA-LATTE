import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_se = tables["ii_se"]
    df = df_portad.merge(df_crh, on="folio", how="inner").merge(df_se, on="folio", how="inner")
    df_filtered = df[(df["se01d"] == 1) & (df["crh02_1"] == 1)]
    df_filtered = df_filtered.dropna(subset=["se01d", "crh02_1"])
    result = (
        df_filtered.groupby(["se01d", "crh02_1"])
        .agg(average_age=("edad", "mean"), household_count=("folio", "nunique"))
        .reset_index()
    )
    return result