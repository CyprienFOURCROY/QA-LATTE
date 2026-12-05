import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # Merge tables on 'folio'
    merged = pd.merge(df_portad, df_vlh, on="folio", how="inner")

    # Filter for households where "Feel safe at home?" is "Very safe" (value 1)
    safe_households = merged[merged["vlh04"] == 1.0]

    # Group by 'ent' (State) and calculate average 'edad' (Age Interviewed)
    result = safe_households.groupby("ent")["edad"].mean().reset_index()

    # Rename columns for clarity
    result.columns = ["State", "average_age"]

    return result