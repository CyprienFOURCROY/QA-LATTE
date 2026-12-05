import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_se = tables["ii_se"]
    df = df_portad.merge(df_in, on="folio", how="inner").merge(df_se, on="folio", how="inner")
    df_filtered = df[(df["in03c_1"] == 1) & (df["se01c"] == 1)]
    result = (
        df_filtered.groupby("ent")["edad"]
        .mean()
        .reset_index(name="average_age")
        .sort_values("average_age", ascending=False)
        .head(10)
    )
    return result