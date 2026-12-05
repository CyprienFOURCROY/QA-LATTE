import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df = pd.merge(df_portad, df_vlh, on="folio", how="inner")
    df_filtered = df[(df["edad"] > 35) & (df["vlh08a"] == 1)]
    result = (
        df_filtered.groupby("ent")
        .size()
        .reset_index(name="count")
        .sort_values(["count", "ent"], ascending=[False, True])
        .head(10)
    )
    return result