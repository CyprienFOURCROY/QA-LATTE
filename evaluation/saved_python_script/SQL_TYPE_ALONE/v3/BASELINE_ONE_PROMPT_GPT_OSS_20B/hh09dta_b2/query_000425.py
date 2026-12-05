import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_su = tables["ii_su"]
    merged = df_portad.merge(df_inr, on="folio", how="inner").merge(df_su, on="folio", how="inner")
    filtered = merged[(merged["su01"] == 1) & (merged["inr02a"] == 1)]
    avg_age = filtered["edad"].mean()
    return pd.DataFrame({"average_age": [avg_age]})