import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_vlh = tables["ii_vlh"]

    # Filter households from Oaxaca
    oaxaca_households = df_portad[df_portad["ent"] == 20]

    # Merge with ii_ah and ii_vlh tables
    merged_df = pd.merge(oaxaca_households, df_ah, on=["folio", "ls"])
    merged_df = pd.merge(merged_df, df_vlh, on=["folio"])

    # Compute average total times entered rob house/business/parcel
    avg_total_times_entered = merged_df["vlh18"].dropna().mean()

    # Filter households with total times entered rob house/business/parcel greater than average
    households_to_keep = merged_df[merged_df["vlh18"] > avg_total_times_entered]

    # Select required columns
    result = households_to_keep[["folio", "ent", "edad", "vlh18", "vlh04"]]

    return result