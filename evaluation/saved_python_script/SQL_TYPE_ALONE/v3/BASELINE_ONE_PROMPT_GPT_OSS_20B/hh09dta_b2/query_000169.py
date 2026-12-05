import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    # Filter households with non-ag business ownership
    df_filtered = df_nna[df_nna["nna01"] == 1]
    # Merge with portad to get age and state
    df_merged = df_filtered.merge(df_portad[["folio", "edad", "ent"]], on="folio", how="inner")
    # Keep only age >= 18
    df_merged = df_merged[df_merged["edad"] >= 18]
    # Compute average age per state
    result = (
        df_merged.groupby("ent", as_index=False)["edad"]
        .mean()
        .rename(columns={"edad": "average_age"})
    )
    return result