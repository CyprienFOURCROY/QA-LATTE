import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_vlh = tables["ii_vlh"]
    df_nna = tables["ii_nna"]

    # Filter households where District buildings abandoned is "Yes" (1)
    abandoned_mask = df_vlh["vlh01a"] == 1.0
    households_abandoned = df_vlh[abandoned_mask]

    # Merge with portad to get state information
    merged_abandoned = pd.merge(households_abandoned, df_portad, on="folio", how="inner")

    # Merge with ah to get value of bicycles
    merged_abandoned = pd.merge(merged_abandoned, df_ah, on="folio", how="inner")

    # Filter for valid ah04c_2 values (Value bicycles)
    merged_abandoned = merged_abandoned[merged_abandoned["ah04c_2"].notna()]

    # Merge with nna to get non-ag business information
    merged_abandoned = pd.merge(merged_abandoned, df_nna, on="folio", how="inner")

    # Filter for valid nna02 values (Last 12 months number non-ag business owned/shared)
    merged_abandoned = merged_abandoned[merged_abandoned["nna02"].notna()]

    # Group by state (ent) and calculate averages
    grouped = merged_abandoned.groupby("ent").agg(
        avg_value_bicycles=("ah04c_2", "mean"),
        avg_non_ag_business=("nna02", "mean")
    ).reset_index()

    # Filter groups where avg_non_ag_business > 1
    result = grouped[grouped["avg_non_ag_business"] > 1]

    return result