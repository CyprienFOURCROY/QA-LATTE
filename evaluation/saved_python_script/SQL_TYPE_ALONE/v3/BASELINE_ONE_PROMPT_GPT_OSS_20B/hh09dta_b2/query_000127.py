import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_inr = tables["ii_inr"]
    df_crh = tables["ii_crh"]
    df_nna = tables["ii_nna"]
    df = df_inr.merge(df_crh, on="folio", how="inner").merge(df_nna, on="folio", how="inner")
    avg_debts = df.loc[df["nna01"] == 1, "crh04_2"].mean()
    result = df.loc[(df["inr02c"] == 1) & (df["crh04_2"] > avg_debts), ["folio", "crh04_2"]].reset_index(drop=True)
    return result