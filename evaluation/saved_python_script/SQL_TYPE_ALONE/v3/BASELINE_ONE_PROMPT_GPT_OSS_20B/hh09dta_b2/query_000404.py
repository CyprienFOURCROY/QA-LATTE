import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_su = tables["ii_su"]
    df_portad = tables["ii_portad"]
    # Filter households where HHM uses a plot/land (su01 == 1)
    df_su_filtered = df_su[df_su["su01"] == 1]
    # Merge with portad on folio to get state (ent)
    df_merged = df_su_filtered.merge(df_portad[["folio", "ent"]], on="folio", how="inner")
    # Replace missing su231 with 0
    df_merged["su231_filled"] = df_merged["su231"].fillna(0)
    # Compute average per state
    result = (
        df_merged.groupby("ent")["su231_filled"]
        .mean()
        .reset_index()
        .rename(columns={"su231_filled": "average_chemical_fertilizer"})
        .sort_values("average_chemical_fertilizer", ascending=False)
        .head(5)
    )
    return result