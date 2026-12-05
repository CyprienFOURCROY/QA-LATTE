import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_filtered = df_portad[df_portad["ls"] == "01"]
    df_merged = df_filtered.merge(df_nna, on="folio", how="inner")
    df_nna_yes = df_merged[df_merged["nna01"] == 1]
    avg_age = df_nna_yes["edad"].mean()
    result = df_nna_yes[df_nna_yes["edad"] > avg_age][["folio", "ent"]]
    return result