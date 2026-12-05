import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_nna = tables["ii_nna"]
    df_crh = tables["ii_crh"]
    df = df_nna.merge(df_crh, on="folio", how="inner")
    avg = df.loc[df["nna01"] == 2, "crh03_2"].mean()
    filtered = df[(df["nna01"] == 1) & (df["crh03_2"] > avg)]
    result = filtered[["folio", "nna01", "crh03_2"]].rename(
        columns={
            "folio": "Household ID",
            "nna01": "HHM owns/shares non-ag business",
            "crh03_2": "Value money paid in pesos last 12 months"
        }
    ).reset_index(drop=True)
    return result