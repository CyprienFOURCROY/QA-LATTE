import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_su = tables["ii_su"]
    df_se = tables["ii_se"]
    merged = df_su.merge(df_se, on="folio", how="inner")
    filtered = merged[merged["su231"] > 0]
    avg = filtered["su231"].mean()
    result = filtered[filtered["su231"] > avg][["folio", "su231", "se05_1a"]]
    return result.reset_index(drop=True)