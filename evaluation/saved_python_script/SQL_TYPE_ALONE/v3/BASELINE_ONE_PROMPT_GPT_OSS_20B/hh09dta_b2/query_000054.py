import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df = df_portad.merge(df_in, on="folio", how="inner")
    df_filtered = df[df["edad"] > 60]
    df_filtered["in02a10_filled"] = df_filtered["in02a10"].fillna(0)
    result = (
        df_filtered.groupby("ent")["in02a10_filled"]
        .mean()
        .reset_index()
        .rename(columns={"in02a10_filled": "average_amount"})
    )
    return result