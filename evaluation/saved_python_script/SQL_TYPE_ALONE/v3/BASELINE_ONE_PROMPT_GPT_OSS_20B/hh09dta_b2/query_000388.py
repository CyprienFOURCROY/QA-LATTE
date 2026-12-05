import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]
    df = df_portad.merge(df_in, on="folio", how="inner").merge(df_crh, on="folio", how="inner")
    filtered = df[(df["edad"] > 18) & (df["in02a10"] > 0) & (df["crh02_1"] == 1)]
    result = (
        filtered.groupby("ent")["edad"]
        .mean()
        .reset_index()
        .rename(columns={"ent": "State", "edad": "average_age"})
        .sort_values("average_age", ascending=False)
        .head(5)
        .reset_index(drop=True)
    )
    return result