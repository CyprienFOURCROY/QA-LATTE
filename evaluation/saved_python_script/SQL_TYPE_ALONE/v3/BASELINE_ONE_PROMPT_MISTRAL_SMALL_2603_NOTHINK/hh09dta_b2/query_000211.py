import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]

    merged = pd.merge(df_portad, df_nna, on="folio", how="inner")
    filtered = merged[merged["nna01"] == 1.0]

    grouped = filtered.groupby("ent")["edad"].mean().reset_index()
    filtered_grouped = grouped[grouped["edad"] > 35]

    result = filtered_grouped.sort_values("edad", ascending=False)

    return result