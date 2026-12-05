import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df = df_nna[df_nna["nna01"] == 1].copy()
    df["nna02_filled"] = df["nna02"].fillna(0)
    df = df.merge(df_portad[["folio", "ent"]], on="folio", how="left")
    result = (
        df.groupby("ent")["nna02_filled"]
        .mean()
        .reset_index()
        .rename(columns={"nna02_filled": "average_nna02"})
        .sort_values("average_nna02", ascending=False)
        .head(5)
    )
    return result