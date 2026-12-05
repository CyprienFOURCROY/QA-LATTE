import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df = pd.merge(df_portad, df_in, on="folio", how="left")
    df["in02a10"] = df["in02a10"].fillna(0)
    result = (
        df.groupby("ent")
        .agg(average_amount=("in02a10", "mean"), households=("folio", "nunique"))
        .reset_index()
        .sort_values("average_amount", ascending=False)
        .head(5)
    )
    return result