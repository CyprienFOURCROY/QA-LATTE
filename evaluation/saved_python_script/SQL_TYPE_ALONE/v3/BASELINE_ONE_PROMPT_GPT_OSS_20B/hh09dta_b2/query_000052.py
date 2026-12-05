import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_nna = tables["ii_nna"]
    df = df_crh.merge(df_nna, on="folio", how="inner")
    df_val = df[df["crh04_1"] == 1]
    avg = df_val[df_val["nna01"] == 2]["crh04_2"].mean()
    result = df_val[(df_val["nna01"] == 1) & (df_val["crh04_2"] > avg)]
    out = result[["folio", "crh04_2", "nna01"]].copy()
    out = out.rename(columns={
        "folio": "Household ID",
        "crh04_2": "Value pesos total debts + interests",
        "nna01": "HHM owns/shares non-ag business"
    })
    return out