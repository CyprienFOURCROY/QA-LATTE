import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_su = tables["ii_su"]
    df_portad = tables["ii_portad"]
    # Filter households that use a plot/land
    df_filtered = df_su[df_su["su01"] == 1.0]
    # Merge with portad to get state
    df_merged = df_filtered.merge(df_portad[["folio", "ent"]], on="folio", how="inner")
    # Replace missing expenses with 0
    df_merged["su231"] = df_merged["su231"].fillna(0.0)
    # Compute average per state
    result = (
        df_merged.groupby("ent")["su231"]
        .mean()
        .reset_index(name="average_chemical_fertilizer")
        .sort_values("average_chemical_fertilizer", ascending=False)
        .head(5)
    )
    return result