import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df = df_portad.merge(df_su, on="folio", how="inner")
    df_filtered = df[(df["ent"] == 20) & (df["su021"] == 1)]
    top5 = df_filtered.nlargest(5, "su231")[["folio", "su231"]]
    return top5