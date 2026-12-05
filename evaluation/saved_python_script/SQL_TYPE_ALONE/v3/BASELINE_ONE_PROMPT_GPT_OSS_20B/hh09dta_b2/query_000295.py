import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_in = tables["ii_in"]
    df_portad = tables["ii_portad"]
    # Filter households with Amount received directly Other Government Program > 0
    df_filtered = df_in[df_in["in02a10"] > 0]
    # Merge with portad to get state and age
    df_merged = df_filtered.merge(df_portad, on="folio", how="inner")
    # Group by state (ent) and compute count and average age
    result = (
        df_merged.groupby("ent")
        .agg(count=("folio", "size"), average_age=("edad", "mean"))
        .reset_index()
    )
    return result