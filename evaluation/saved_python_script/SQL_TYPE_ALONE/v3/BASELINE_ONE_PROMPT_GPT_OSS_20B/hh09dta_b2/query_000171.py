import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]
    # Keep households where HHM owns electronic device (Yes = 1)
    df_filtered = df_ah[df_ah["ah03e"] == 1].drop_duplicates(subset="folio")
    # Merge with household info to get state
    df_merged = df_filtered.merge(df_portad[["folio", "ent"]], on="folio", how="inner")
    # Compute average value of electronic device per state
    avg_df = (
        df_merged.groupby("ent")["ah04e_2"]
        .mean()
        .reset_index()
        .rename(columns={"ent": "State", "ah04e_2": "average_value_electronic_device"})
    )
    # Filter states with average > 10000 and take top 5
    result = (
        avg_df[avg_df["average_value_electronic_device"] > 10000]
        .sort_values("average_value_electronic_device", ascending=False)
        .head(5)
        .reset_index(drop=True)
    )
    return result