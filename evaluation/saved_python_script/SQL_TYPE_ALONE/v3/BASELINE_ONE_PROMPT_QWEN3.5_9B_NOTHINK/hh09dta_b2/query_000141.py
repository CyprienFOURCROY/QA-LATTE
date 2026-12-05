import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_crh = tables["ii_crh"]
    df_su = tables["ii_su"]

    # Filter households where "Last 12 months money owed credit/loans" is "Value"
    # This corresponds to crh02_1 == 1
    mask = df_crh["crh02_1"] == 1.0
    df_filtered = df_crh[mask].copy()

    # Group by folio and aggregate
    # We need to sum "Last 12 months money value in pesos owed credit/loans" (crh02_2)
    # Missing values count as 0, so sum() works directly on float32 with NaNs if we fillna(0)
    # However, the instruction says "missing values count as 0", so we fillna(0) before summing.
    
    # Group by folio
    grouped = df_filtered.groupby("folio")["crh02_2"].agg(["sum", "count"]).reset_index()
    grouped.columns = ["folio", "total_owed", "count_households"]

    # Filter groups with at least 50 households
    grouped = grouped[grouped["count_households"] >= 50]

    # Filter groups where total_owed > 100000
    grouped = grouped[grouped["total_owed"] > 100000]

    # Sort by total_owed descending
    grouped = grouped.sort_values("total_owed", ascending=False)

    # Take top 10
    result = grouped.head(10)

    # Format output columns as requested: "total_last_12_months_money_value_in_pesos_owed_credit_loans" and "total_number_of_households"
    # The question asks for "Which 10 result with ... have the highest total ...". 
    # The output should be a DataFrame with the totals and counts.
    # Let's name the columns appropriately based on the question's phrasing.
    
    result = result.rename(columns={
        "total_owed": "total_last_12_months_money_value_in_pesos_owed_credit_loans",
        "count_households": "total_number_of_households"
    })

    return result