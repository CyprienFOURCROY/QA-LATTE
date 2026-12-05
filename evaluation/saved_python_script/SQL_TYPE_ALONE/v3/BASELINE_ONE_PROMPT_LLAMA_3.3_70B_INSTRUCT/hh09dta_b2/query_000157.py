import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_nna = tables["ii_nna"]
    df_vlh = tables["ii_vlh"]
    df_portad = tables["ii_portad"]

    # Filter households whose "HHM owns/shares non-ag business" is "Yes"
    df_nna_filtered = df_nna[df_nna["nna01"] == 1.0]

    # Merge df_nna_filtered with df_vlh and df_portad
    df_merged = pd.merge(df_nna_filtered, df_vlh, on="folio")
    df_merged = pd.merge(df_merged, df_portad, on="folio")

    # Compute average "Total times entered rob house/business/parcel since 2005" over all these households
    avg_vlh18a = df_merged["vlh18a"].mean(skipna=True)

    # Filter households whose "Total times entered rob house/business/parcel since 2005" is greater than the average
    df_result = df_merged[df_merged["vlh18a"] > avg_vlh18a]

    # Select required columns
    df_result = df_result[["folio", "ent", "vlh18a"]]

    return df_result