import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_su = tables["ii_su"]
    df = df_ah.merge(df_su, on="folio", how="inner")
    df_yes = df[df["ah03d"] == 1]
    df_no = df[df["ah03d"] == 3]
    avg_su231 = df_no["su231"].mean(skipna=True)
    result = df_yes[df_yes["su231"] > avg_su231][["folio", "su231"]].reset_index(drop=True)
    return result