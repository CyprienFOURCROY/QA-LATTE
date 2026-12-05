import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    merged = pd.merge(df_portad, df_su, on="folio", how="inner")
    filtered = merged[merged["su01"] == 1]
    filtered["su231"] = filtered["su231"].fillna(0)
    result = (
        filtered.groupby("ent")["su231"]
        .mean()
        .reset_index()
        .rename(columns={"su231": "average_chemical_fertilizer"})
    )
    return result