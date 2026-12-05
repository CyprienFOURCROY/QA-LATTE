import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    # Merge on household ID
    df = pd.merge(df_portad, df_vlh, on="folio", how="inner")
    # Compute average of vlh18a over households with vlh18a > 0
    avg_val = df.loc[df["vlh18a"] > 0, "vlh18a"].mean()
    # Filter for Oaxaca (ent == 20) and vlh18a > average
    filtered = df[(df["ent"] == 20) & (df["vlh18a"] > avg_val)]
    # Take first 10 in original order
    result = filtered.head(10)[["folio", "vlh18a", "ent"]]
    return result