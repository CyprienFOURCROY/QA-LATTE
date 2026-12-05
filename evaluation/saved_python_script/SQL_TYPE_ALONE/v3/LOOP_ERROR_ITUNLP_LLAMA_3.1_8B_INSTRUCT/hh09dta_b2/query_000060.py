import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_vlh = tables["ii_vlh"]
    df_crh = tables["ii_crh"]
    df_portad = tables["ii_portad"]

    # Filter households for which the answer to "Feel safe at home?" is "Very safe" or "Safe"
    safe_households = df_vlh[(df_vlh["vlh04"] == 1) | (df_vlh["vlh04"] == 2)]

    # Filter households for which "Last 12 months money owed credit/loans" is "Value"
    value_households = safe_households.merge(df_crh, on="folio")[df_crh["crh04_1"] == 1]

    # Filter out rows with missing values in "Value pesos total debts + interests"
    value_households = value_households.dropna(subset=["crh04_2"])

    # Merge with ii_portad to get "State"
    merged_df = value_households.merge(df_portad, on="folio")

    # Filter out rows with missing values in "State"
    merged_df = merged_df.dropna(subset=["ent"])

    # Group by "State" and calculate the average "Value pesos total debts + interests"
    avg_debts = merged_df.groupby("ent")["crh04_2"].mean().reset_index()

    # Filter the top 5 values of "State" with the highest average "Value pesos total debts + interests"
    top_5_states = avg_debts.nlargest(5, "crh04_2")

    return top_5_states