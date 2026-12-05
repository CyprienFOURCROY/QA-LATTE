import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]
    df_vlh = tables["ii_vlh"]

    avg_age_oaxaca = df_portad.loc[df_portad["ent"] == 20, "edad"].mean()

    df_merged = df_portad.merge(df_ah, on=["folio", "ls"], how="left")
    df_merged = df_merged.merge(df_nna, on="folio", how="left")
    df_merged = df_merged.merge(df_vlh, on="folio", how="left")

    result = df_merged[(df_merged["ah03d"] == 1) & (df_merged["edad"] < avg_age_oaxaca)]

    return result