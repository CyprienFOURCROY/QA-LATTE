import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]
    df_nna = tables["ii_nna"]

    df = df_vlh.merge(df_nna, on="folio", how="inner")
    df = df.merge(df_crh, on="folio", how="inner")
    df = df.merge(df_portad[["folio", "ent"]], on="folio", how="inner")

    df_filtered = df[
        (df["vlh04"].isin([3, 4])) &
        (df["nna01"] == 1) &
        (df["crh03_1"] == 1)
    ]

    result = (
        df_filtered
        .groupby("ent")["crh03_2"]
        .mean()
        .reset_index()
        .rename(columns={"crh03_2": "average_value"})
        .sort_values("average_value", ascending=False)
        .head(5)
    )

    return result