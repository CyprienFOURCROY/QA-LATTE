import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    merged = df_portad.merge(df_inr, on="folio", how="inner")
    filtered = merged[merged["inr02c"] == 1]
    agg = filtered.groupby("ent").agg(
        average_inr03c=("inr03c", "mean"),
        count=("folio", "nunique")
    )
    result = agg[agg["average_inr03c"] > 0].sort_values(
        "average_inr03c", ascending=False
    ).reset_index()
    return result