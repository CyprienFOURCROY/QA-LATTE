import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    # Merge on household ID
    df = pd.merge(df_portad, df_in, on="folio", how="inner")
    # Filter for Oaxaca (ent == 20) and positive PROCAMPO amount
    df_filtered = df[(df["ent"] == 20) & (df["in02a2"] > 0)]
    # Sort by age descending and take top 4
    result = df_filtered.sort_values("edad", ascending=False)[["folio", "edad", "in02a2"]].head(4).reset_index(drop=True)
    return result