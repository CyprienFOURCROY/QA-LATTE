import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_nna = tables["ii_nna"]
    df_portad = tables["ii_portad"]
    # Filter households with non-ag business ownership
    df_filtered = df_nna[df_nna["nna01"] == 1]
    # Merge with portad to get age and state
    df_merged = df_filtered.merge(df_portad, on="folio", how="inner")
    # Compute average age per state
    result = (
        df_merged.groupby("ent")["edad"]
        .mean()
        .reset_index()
        .rename(columns={"edad": "average_age"})
    )
    return result