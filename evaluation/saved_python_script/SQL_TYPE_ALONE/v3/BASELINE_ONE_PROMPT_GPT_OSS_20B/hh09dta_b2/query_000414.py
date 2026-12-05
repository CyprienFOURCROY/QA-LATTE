import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df = df_portad.merge(df_nna, on="folio", how="inner")
    df_filtered = df[df["nna01"] == 1]
    result = (
        df_filtered.groupby("ent")["edad"]
        .mean()
        .reset_index()
        .rename(columns={"ent": "State", "edad": "average_age"})
        .sort_values("average_age", ascending=False)
        .head(5)
        .reset_index(drop=True)
    )
    return result