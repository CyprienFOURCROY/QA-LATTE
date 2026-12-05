import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_nna = tables["ii_nna"]
    df_su = tables["ii_su"]
    df = df_nna.merge(df_su, on="folio", how="inner")
    df_filtered = df[(df["nna01"] == 1) & (df["su03"] > 0.5)]
    df_result = df_filtered[["folio", "su03"]].sort_values(by="su03", ascending=False).reset_index(drop=True)
    return df_result