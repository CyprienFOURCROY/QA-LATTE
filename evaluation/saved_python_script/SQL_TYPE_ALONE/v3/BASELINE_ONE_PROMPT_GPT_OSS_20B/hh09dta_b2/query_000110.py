import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    # Filter households with "Last 12 months money owed credit/loans" == Value (1)
    df_filtered = df_crh[df_crh["crh02_1"] == 1]
    # Drop rows with missing crh02_2
    df_filtered = df_filtered.dropna(subset=["crh02_2"])
    # Merge with portad on folio
    df_merged = df_filtered.merge(df_portad, on="folio", how="inner")
    # Group by state (ent) and compute averages
    agg = (
        df_merged.groupby("ent")
        .agg(avg_owed=("crh02_2", "mean"),
              avg_age=("edad", "mean"))
        .reset_index()
    )
    # Get top 5 states by avg_owed descending
    result = agg.sort_values("avg_owed", ascending=False).head(5)
    # Rename columns to match requested output
    result = result.rename(columns={"ent": "State"})
    return result[["State", "avg_owed", "avg_age"]]