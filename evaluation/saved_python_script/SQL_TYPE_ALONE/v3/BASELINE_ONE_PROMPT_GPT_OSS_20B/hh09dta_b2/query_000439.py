import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    result = (
        df_portad.groupby("ent")["edad"]
        .max()
        .reset_index()
        .rename(columns={"ent": "State", "edad": "MaxAge"})
        .sort_values("MaxAge", ascending=False)
        .head(5)
        .reset_index(drop=True)
    )
    return result