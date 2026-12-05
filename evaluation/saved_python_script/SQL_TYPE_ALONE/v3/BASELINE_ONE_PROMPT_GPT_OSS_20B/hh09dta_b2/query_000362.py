import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    merged = df_portad.merge(df_se, on="folio", how="inner")
    filtered = merged[merged["se01d"] == 1]
    avg_age = filtered["edad"].mean()
    result = merged[
        (merged["se01d"] == 1) &
        (merged["se01e"] == 1) &
        (merged["edad"] > avg_age)
    ][["folio", "edad", "ent", "se01e", "se05_1b"]]
    return result