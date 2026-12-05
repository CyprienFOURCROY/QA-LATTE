import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]
    df = pd.merge(df_ah, df_in, on=["folio", "ls"], how="inner")
    avg = df[(df["ah03d"] == 1) & (df["in02a10"] > 0)]["in02a10"].mean()
    filtered = df[((df["ah03d"] != 1) | df["ah03d"].isna()) & (df["in02a10"] > 0) & (df["in02a10"] > avg)]
    result = filtered.sort_values(by="in02a10", ascending=False).head(50)
    return result[["folio", "in02a10", "ah03d"]].rename(columns={
        "folio": "Household ID",
        "in02a10": "Amount received directly Other Government Program",
        "ah03d": "HHM owns motor vehicle?"
    })