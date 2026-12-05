import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_ah = tables["ii_ah"]

    # Merge portad with vlh on folio
    merged = pd.merge(df_portad, df_vlh, on="folio", how="inner")

    # Filter for households where "Feel safe at home?" is "Very safe" or "Safe" (values 1 or 2)
    safe_households = merged[merged["vlh04"].isin([1.0, 2.0])]

    # Calculate total times entered rob since 2005 (vlh18a) with missing values as 0
    safe_households["total_rob_since_2005"] = safe_households["vlh18a"].fillna(0)

    # Group by state (ent) and calculate average of total_rob_since_2005
    result = safe_households.groupby("ent")["total_rob_since_2005"].mean().reset_index()

    # Sort by average in descending order and take top 5
    result = result.sort_values("total_rob_since_2005", ascending=False).head(5)

    # Rename columns for clarity
    result.columns = ["State", "Average_Total_Rob_Since_2005"]

    return result