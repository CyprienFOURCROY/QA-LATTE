import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Filter households whose "Last 5 years HH: lost viv/neg natural disaster" is "Yes"
    df_filtered = df_crh[df_crh["se01d"] == 1]

    # Merge with ii_portad to get the "State" column
    df_merged = pd.merge(df_filtered, df_portad, on="folio")

    # Filter out missing values in "crh04_2" (Value pesos total debts + interests)
    df_filtered = df_merged[df_merged["crh04_2"].notna()]

    # Group by "ent" (State) and calculate the average of "crh04_2"
    df_grouped = df_filtered.groupby("ent")["crh04_2"].mean().reset_index()

    # Sort by average in descending order and select the top 10
    df_sorted = df_grouped.sort_values(by="crh04_2", ascending=False).head(10)

    return df_sorted