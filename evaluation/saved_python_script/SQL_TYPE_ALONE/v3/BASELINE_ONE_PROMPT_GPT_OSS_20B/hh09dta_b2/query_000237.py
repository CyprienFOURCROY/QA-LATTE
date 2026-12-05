import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_inr = tables["ii_inr"]
    df_crh = tables["ii_crh"]
    df = pd.merge(df_inr, df_crh, on="folio", how="inner")
    df_filtered = df[(df["inr02a"] == 1) & (df["crh04_1"] == 1)]
    avg = df_filtered["crh04_2"].mean()
    result = df_filtered[df_filtered["crh04_2"] > avg][["folio", "crh04_2"]].reset_index(drop=True)
    return result