import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_se = tables["ii_se"]

    # Merge tables to get state and se01b information
    merged = pd.merge(df_portad, df_se, on="folio", how="inner")
    merged = pd.merge(merged, df_in, on="folio", how="inner")

    # Filter households where se01b (disease/accident/hospital) is 1 (Yes)
    filtered = merged[merged["se01b"] == 1.0]

    # Group by state (ent) and calculate average of in02a10 (Amount received directly Other Government Program)
    grouped = filtered.groupby("ent")["in02a10"].mean().reset_index()

    # Filter groups with average > 1000
    result = grouped[grouped["in02a10"] > 1000]

    return result