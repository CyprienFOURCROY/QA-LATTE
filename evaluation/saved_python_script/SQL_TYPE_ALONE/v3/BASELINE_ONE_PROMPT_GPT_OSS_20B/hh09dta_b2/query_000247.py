import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_nna = tables["ii_nna"]
    df_crh = tables["ii_crh"]
    df = pd.merge(df_nna, df_crh, on="folio", how="inner")
    avg_value = df.loc[df["crh03_1"] == 1, "crh03_2"].mean()
    result = df.loc[
        (df["nna01"] == 1) &
        (df["crh03_1"] == 1) &
        (df["crh03_2"] > avg_value),
        ["folio", "crh03_2"]
    ].reset_index(drop=True)
    return result