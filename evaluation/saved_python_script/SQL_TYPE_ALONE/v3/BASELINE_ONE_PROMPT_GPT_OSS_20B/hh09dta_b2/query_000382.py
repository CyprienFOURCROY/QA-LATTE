import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    avg_age = df_portad["edad"].mean()
    merged = pd.merge(df_portad, df_in, on="folio", how="inner")
    filtered = merged[(merged["edad"] > avg_age) & (merged["in02a10"] > 0)]
    result = filtered.sort_values(by="edad", ascending=False).head(3)
    return result