import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    # Merge on household ID
    df = df_portad.merge(df_su, on="folio", how="inner")
    # Filter households with Parcels/Owned Land = Yes (su021 == 1)
    df_yes = df[df["su021"] == 1]
    # Group by state and compute average chemical fertilizer expense
    result = (
        df_yes.groupby("ent")["su231"]
        .mean()
        .reset_index()
        .rename(columns={"su231": "average_su231"})
    )
    # Keep only states with average > 500
    result = result[result["average_su231"] > 500]
    return result