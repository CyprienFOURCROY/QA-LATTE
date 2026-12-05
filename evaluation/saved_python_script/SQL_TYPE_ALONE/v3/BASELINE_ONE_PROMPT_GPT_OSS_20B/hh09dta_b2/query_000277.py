import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_su = tables["ii_su"]
    avg_paid = df_crh.loc[df_crh["crh03_1"] == 1, "crh03_2"].mean()
    result = df_su.loc[
        (df_su["su01"] == 1) & (df_su["su231"] > avg_paid),
        ["folio", "su231"]
    ].reset_index(drop=True)
    return result