import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_vlh = tables["ii_vlh"]
    merged = df_ah.merge(df_vlh, on="folio", how="inner")
    filtered = merged[(merged["ah03d"] == 1) & (merged["vlh08a"] == 1)]
    count = filtered["folio"].nunique()
    return pd.DataFrame({"total_households": [count]})