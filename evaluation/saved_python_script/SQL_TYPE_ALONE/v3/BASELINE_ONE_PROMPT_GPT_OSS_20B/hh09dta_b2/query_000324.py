import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_vlh = tables["ii_vlh"]
    df_portad = tables["ii_portad"]
    # Merge on household ID
    df = df_vlh.merge(df_portad, on="folio", how="inner")
    # Filter households feeling unsafe or very unsafe
    df_filtered = df[df["vlh04"].isin([3, 4])]
    # Count per state
    counts = df_filtered.groupby("ent").size().reset_index(name="count")
    # Get 5 states with lowest counts
    result = counts.nsmallest(5, "count")
    return result