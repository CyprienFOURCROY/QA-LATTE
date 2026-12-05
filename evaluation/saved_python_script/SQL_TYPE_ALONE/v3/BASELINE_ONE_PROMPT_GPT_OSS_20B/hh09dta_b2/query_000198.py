import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_crh = tables["ii_crh"]
    
    df = (
        df_portad.merge(df_inr[["folio", "inr02a"]], on="folio", how="inner")
        .merge(df_crh[["folio", "crh02_1"]], on="folio", how="inner")
    )
    
    df_filtered = df[(df["inr02a"] == 1) & (df["crh02_1"] == 1)]
    
    result = (
        df_filtered.groupby("ent")
        .agg(Count=("folio", "nunique"), Average_Age=("edad", "mean"))
        .reset_index()
        .sort_values("Count", ascending=False)
        .head(5)
        .rename(columns={"ent": "State"})
    )
    
    return result