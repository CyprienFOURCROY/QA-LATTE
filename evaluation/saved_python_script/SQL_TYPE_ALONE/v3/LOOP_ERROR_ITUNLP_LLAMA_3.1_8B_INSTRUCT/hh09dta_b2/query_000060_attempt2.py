import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]

    # Filter households for which the answer to "Feel safe at home?" is "Very safe" or "Safe"
    safe_households = df_vlh[(df_vlh["vlh04"] == 1) | (df_vlh["vlh04"] == 2)]

    # Filter households for which "Last 12 months money owed credit/loans" is "Value"
    value_households = safe_households[df_crh["crh04_1"] == 1]

    # Merge the two dataframes on "folio"
    merged_df = pd.merge(value_households, df_crh, on="folio")

    # Filter out rows with missing values in "Value pesos total debts + interests"
    merged_df = merged_df.dropna(subset=["crh04_2"])

    # Group by "State" and calculate the average "Value pesos total debts + interests"
    avg_debts = merged_df.groupby("ent")["crh04_2"].mean().reset_index()

    # Filter the top 5 values of "State" with the highest average "Value pesos total debts + interests"
    top_5_states = avg_debts.nlargest(5, "crh04_2")

    return top_5_states