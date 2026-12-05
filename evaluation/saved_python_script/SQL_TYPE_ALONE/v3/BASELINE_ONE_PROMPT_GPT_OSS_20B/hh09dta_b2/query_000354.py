import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    # Filter households with positive amount received directly Other Government Program
    df_filtered = df_in[df_in["in02a10"] > 0]
    # Merge with portad to get state
    df_merged = df_filtered.merge(df_portad[["folio", "ent"]], on="folio", how="inner")
    # Group by state and compute average amount and count of households
    result = (
        df_merged.groupby("ent")
        .agg(
            average_amount=("in02a10", "mean"),
            count=("folio", "nunique")
        )
        .reset_index()
        .sort_values(by="average_amount", ascending=False)
    )
    return result