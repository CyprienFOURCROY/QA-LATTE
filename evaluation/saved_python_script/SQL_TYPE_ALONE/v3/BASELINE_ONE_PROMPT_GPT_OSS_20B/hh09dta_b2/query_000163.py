import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_su = tables["ii_su"]

    df_vlh_filtered = df_vlh[df_vlh["vlh08a"] == 1]
    df_su_filtered = df_su[df_su["su01"] == 1]

    df_merged = df_vlh_filtered.merge(df_su_filtered, on="folio", how="inner")
    df_merged = df_merged.merge(df_portad, on="folio", how="inner")

    result = (
        df_merged.groupby("ent")["edad"]
        .mean()
        .reset_index()
        .rename(columns={"edad": "average_age"})
        .sort_values("average_age", ascending=False)
        .head(3)
    )

    return result