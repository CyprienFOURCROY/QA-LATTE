import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_nna = tables["ii_nna"]
    df_su = tables["ii_su"]
    avg_su231 = df_su.loc[df_su["su01"] == 1, "su231"].mean()
    df_filtered = df_nna[df_nna["nna01"] == 1]
    df_merged = df_filtered.merge(df_su[["folio", "su231"]], on="folio", how="inner")
    df_merged = df_merged[df_merged["su231"] > avg_su231]
    df_result = df_merged.sort_values("su231", ascending=False).head(5)
    return df_result[["folio", "nna02", "su231"]]