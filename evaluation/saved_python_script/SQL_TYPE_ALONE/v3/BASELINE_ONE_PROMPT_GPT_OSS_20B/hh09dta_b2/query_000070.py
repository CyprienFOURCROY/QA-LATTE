import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    # Filter households where vlh04 == 1 (Very safe)
    df_safe = df_vlh[df_vlh["vlh04"] == 1]
    # Merge with portad on folio
    df_merged = pd.merge(df_safe, df_portad, on="folio", how="inner")
    # Group by state (ent) and compute mean age
    result = (
        df_merged.groupby("ent", as_index=False)["edad"]
        .mean()
        .rename(columns={"edad": "average_age"})
    )
    return result