import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]

    merged = pd.merge(df_portad, df_nna, on="folio", how="inner")
    filtered = merged[merged["nna01"] == 1.0]

    result = filtered.groupby("ent")["edad"].mean().reset_index()
    result.columns = ["State", "average_age"]

    return result