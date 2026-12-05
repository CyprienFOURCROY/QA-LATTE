import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_crh = tables["ii_crh"]
    
    df = (
        df_portad.merge(df_vlh[["folio", "vlh04"]], on="folio", how="inner")
        .merge(df_crh[["folio", "crh02_1"]], on="folio", how="inner")
    )
    
    df_filtered = df[(df["vlh04"].isin([1, 2])) & (df["crh02_1"] == 1)]
    
    result = (
        df_filtered.groupby("ent")
        .agg(average_age=("edad", "mean"), household_count=("folio", "nunique"))
        .reset_index()
        .sort_values("average_age", ascending=False)
    )
    
    return result