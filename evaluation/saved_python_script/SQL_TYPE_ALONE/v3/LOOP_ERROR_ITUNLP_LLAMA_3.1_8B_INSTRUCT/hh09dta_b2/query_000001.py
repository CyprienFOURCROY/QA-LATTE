import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_su = tables["ii_su"]

    # Filter households with "Parcels/Owned Land" as "Yes"
    df_filtered = df_su[df_su["su021"] == 1]

    # Merge with ii_crh table to get "Value pesos total debts + interests"
    df_merged = pd.merge(df_filtered, df_crh, on="folio")

    # Filter out missing values for "Value pesos total debts + interests"
    df_merged = df_merged.dropna(subset=["crh04_2"])

    # Group by "State" and calculate average "Value pesos total debts + interests"
    df_grouped = df_merged.groupby("ent")["crh04_2"].mean().reset_index()

    # Filter out states with average "Value pesos total debts + interests" less than or equal to 5000
    df_filtered = df_grouped[df_grouped["crh04_2"] > 5000]

    # Sort by average "Value pesos total debts + interests" in descending order
    df_sorted = df_filtered.sort_values(by="crh04_2", ascending=False)

    # Select top 5 states
    df_top_5 = df_sorted.head(5)

    # Group by "State" and count the number of households
    df_count = df_merged.groupby("ent").size().reset_index(name="count")

    # Merge with df_top_5 to get the count of households for each state
    df_merged = pd.merge(df_count, df_top_5[["ent"]], on="ent")

    # Group by "State" and calculate average "Value pesos total debts + interests"
    df_grouped = df_merged.groupby("ent")["crh04_2"].mean().reset_index()

    # Merge with df_top_5 to get the average "Value pesos total debts + interests" for each state
    df_merged = pd.merge(df_top_5, df_grouped, on="ent")

    # Return the result
    return df_merged