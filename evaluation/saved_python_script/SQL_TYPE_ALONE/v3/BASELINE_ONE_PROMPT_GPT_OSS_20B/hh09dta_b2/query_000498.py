import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]

    # Merge tables on household ID
    df = df_portad.merge(df_in, on="folio", how="inner").merge(df_crh, on="folio", how="inner")

    # Apply filters
    mask = (
        (df["in02a10"] > 0) &
        (df["ent"] == 20) &
        (df["crh02_1"].isin([1, 2]))
    )
    df_filtered = df[mask]

    # Count households per crh02_1 value
    counts = (
        df_filtered
        .groupby("crh02_1")
        .size()
        .reset_index(name="count")
    )

    # Total households with a recorded 'Feel safe at home?'
    total_safe = df_vlh["vlh04"].notna().sum()

    # Keep only groups with count less than total_safe
    result = counts[counts["count"] < total_safe]

    return result