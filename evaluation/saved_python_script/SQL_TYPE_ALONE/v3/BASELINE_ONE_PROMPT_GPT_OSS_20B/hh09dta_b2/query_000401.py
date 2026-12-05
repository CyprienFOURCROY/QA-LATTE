import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_su = tables["ii_su"]
    df = df_portad.merge(df_inr, on="folio", how="inner").merge(df_su, on="folio", how="inner")
    df_filtered = df[(df["su01"] == 1) & (df["inr02a"] == 1)]
    result = (
        df_filtered.groupby("ent")
        .agg(
            avg_chemical_fertilizer=("su231", "mean"),
            avg_seeds=("su234", "mean"),
        )
        .reset_index()
    )
    result = result[
        (result["avg_chemical_fertilizer"] > 150)
        & (result["avg_seeds"] > 100)
    ]
    result = result.sort_values("avg_chemical_fertilizer", ascending=False)
    return result[["ent", "avg_chemical_fertilizer", "avg_seeds"]]