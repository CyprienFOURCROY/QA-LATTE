import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df = pd.merge(df_portad, df_nna, on="folio", how="inner")
    avg_age = df[(df["ent"] == 20) & (df["nna01"] == 0)]["edad"].mean()
    result = df[(df["ent"] == 20) & (df["nna01"] == 1) & (df["edad"] > avg_age)]
    return result[["folio", "edad", "nna01"]]