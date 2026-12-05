import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Merge portad and crh on folio
    merged = pd.merge(df_portad, df_crh, on="folio", how="inner")

    # Filter for households where "Feel safe at home?" is "Very safe" or "Safe"
    safe_home = merged[merged["vlh04"].isin([1, 2])]

    # Filter for households where "Last 12 months money owed credit/loans" is "Value"
    has_debt = safe_home[safe_home["crh03_1"] == 1]

    # Calculate average "Value pesos total debts + interests" by state
    result = has_debt.groupby("ent").agg(
        avg_debt=("crh04_2", "mean")
    ).reset_index()

    # Sort by average debt descending and take top 5 states
    result = result.sort_values("avg_debt", ascending=False).head(5)

    return result