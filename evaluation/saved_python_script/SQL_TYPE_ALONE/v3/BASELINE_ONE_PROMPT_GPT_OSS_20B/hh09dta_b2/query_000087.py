import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    merged = pd.merge(df_portad, df_nna, on="folio", how="inner")
    avg_age = merged["edad"].mean()
    filtered = merged[(merged["edad"] > avg_age) & (merged["nna01"] == 1)]
    avg_nna02 = filtered["nna02"].mean()
    return pd.DataFrame({"average_nna02": [avg_nna02]})