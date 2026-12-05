import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_portad = tables["ii_portad"]
    filtered = df_crh[df_crh["crh02_1"] == 1]
    merged = filtered.merge(df_portad[["folio", "ent"]], on="folio", how="inner")
    result = merged.groupby("ent")["crh02_2"].mean().reset_index()
    result.rename(columns={"crh02_2": "average_value"}, inplace=True)
    return result