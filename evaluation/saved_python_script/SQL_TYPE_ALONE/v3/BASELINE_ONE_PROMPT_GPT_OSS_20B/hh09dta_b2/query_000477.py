import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]
    df = pd.merge(df_ah, df_crh, on=["folio", "ls"], how="inner")
    df_no = df[(df["ah03d"] == 3) & (df["crh04_1"] == 1)]
    avg = df_no["crh04_2"].mean()
    df_yes = df[(df["ah03d"] == 1) & (df["crh04_1"] == 1) & (df["crh04_2"] > avg)]
    result = df_yes[["folio", "ah03d", "crh04_2"]].drop_duplicates()
    result = result.rename(columns={"ah03d": "HHM owns motor vehicle?", "crh04_2": "Value pesos total debts + interests"})
    return result.reset_index(drop=True)