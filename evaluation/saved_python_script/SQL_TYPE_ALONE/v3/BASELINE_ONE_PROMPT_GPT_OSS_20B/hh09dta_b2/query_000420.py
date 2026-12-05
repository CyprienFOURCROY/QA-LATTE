import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]
    merged = pd.merge(df_portad, df_ah, on=["folio", "ls"], how="inner")
    merged = pd.merge(merged, df_in, on="folio", how="inner")
    filtered = merged[
        (merged["rel"] == 20) &
        (merged["ah04f_2"] > 0) &
        (merged["in02a10"] > 0)
    ]
    result = filtered.sort_values(by="ah04f_2", ascending=False).head(7)
    return result