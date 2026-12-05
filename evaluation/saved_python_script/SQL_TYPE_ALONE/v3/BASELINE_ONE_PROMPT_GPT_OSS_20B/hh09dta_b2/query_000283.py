import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]
    df = df_portad.merge(df_crh, on="folio", how="inner").merge(df_vlh, on="folio", how="inner")
    filtered = df[(df["ent"] == 20) & (df["vlh07b"] == 1) & (df["crh02_1"] == 1)]
    result = filtered.groupby("ent")["crh02_2"].mean().reset_index(name="average_crh02_2")
    return result