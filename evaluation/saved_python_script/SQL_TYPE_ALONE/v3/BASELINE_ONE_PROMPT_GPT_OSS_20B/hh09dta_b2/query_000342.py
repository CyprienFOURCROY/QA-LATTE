import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df = pd.merge(df_portad, df_su, on="folio", how="inner")
    df_filtered = df[(df["su01"] == 1) & (df["ent"] == 20)]
    avg_workers = df_filtered["su237"].mean()
    df_above_avg = df_filtered[df_filtered["su237"] > avg_workers]
    result = df_above_avg.sort_values("su237", ascending=False).head(8)[["folio", "su237"]]
    return result