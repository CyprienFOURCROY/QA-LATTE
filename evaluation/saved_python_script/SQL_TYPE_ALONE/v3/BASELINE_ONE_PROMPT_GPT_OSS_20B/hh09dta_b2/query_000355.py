import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    merged = pd.merge(df_portad, df_in[["folio", "in03a"]], on="folio", how="inner")
    avg_age = merged["edad"].mean()
    filtered = merged[(merged["in03a"] == 1) & (merged["edad"] > avg_age)]
    result = filtered.sort_values("edad", ascending=False).head(7)[["folio", "edad", "in03a"]]
    return result