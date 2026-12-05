import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_inr = tables["ii_inr"]
    df_crh = tables["ii_crh"]

    # Filter rows where "Last 12 months HHM produce/sell dairy food" is "Yes"
    df_inr_filtered = df_inr[df_inr["inr02a"] == 1.0]

    # Merge with df_crh on "Household ID"
    df_merged = pd.merge(df_inr_filtered, df_crh, on="folio")

    # Filter rows where "Total debts + interests" is "Value"
    df_crh_filtered = df_merged[df_merged["crh04_1"] == 1.0]

    # Compute average "Value pesos total debts + interests" (ignoring missing values)
    avg_total_debts = df_crh_filtered["crh04_2"].dropna().mean()

    # Filter rows where "Value pesos total debts + interests" is greater than the average
    df_result = df_crh_filtered[df_crh_filtered["crh04_2"] > avg_total_debts]

    # Select "Household ID" and "Value pesos total debts + interests"
    df_result = df_result[["folio", "crh04_2"]]

    return df_result