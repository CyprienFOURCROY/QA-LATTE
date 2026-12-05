import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]
    df = df_portad.merge(df_ah, on=["folio", "ls"], how="inner")
    df = df.merge(df_in, on=["folio", "ls"], how="inner")
    df_filtered = df[(df["edad"] > 30) & (df["ah03d1"] == 1) & (df["in02a10"] > 0)]
    result = (
        df_filtered.groupby("ent")["ah04a_2"]
        .mean()
        .reset_index()
        .rename(columns={"ent": "State", "ah04a_2": "AverageValueLivingHouse"})
        .sort_values("AverageValueLivingHouse", ascending=False)
        .head(3)
    )
    return result