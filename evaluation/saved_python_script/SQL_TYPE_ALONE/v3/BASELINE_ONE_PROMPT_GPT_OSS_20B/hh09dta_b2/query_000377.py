import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df = df_portad.merge(df_ah, on="folio", how="inner")
    ver_avg = df[(df["ent"] == 30) & (df["ah03a"] == 1)]["ah04a_2"].mean()
    res = df[(df["ent"] == 20) & (df["ah03a"] == 1) & (df["ah04a_2"] > ver_avg)]
    res = res.sort_values("ah04a_2", ascending=False).head(3)
    res = res[["folio", "ent", "ah04a_2"]].rename(columns={"folio": "Household ID", "ent": "State", "ah04a_2": "Value living house"})
    return res