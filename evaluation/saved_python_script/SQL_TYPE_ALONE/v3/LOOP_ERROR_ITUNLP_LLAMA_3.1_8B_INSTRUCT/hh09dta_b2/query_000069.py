import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_crh = tables["ii_crh"]

    # Filter households whose "Last 5 years HH: lost viv/neg natural disaster" is "Yes"
    df_filtered = df_se[df_se["se01d"] == 1]

    # Merge the filtered households with the other two tables
    df_merged = pd.merge(df_filtered, df_portad, on="folio")
    df_merged = pd.merge(df_merged, df_crh, on="folio")

    # Filter out missing values for "Value pesos total debts + interests"
    df_merged = df_merged.dropna(subset=["crh04_2"])

    # Group by "State" and calculate the average of "Value pesos total debts + interests"
    df_grouped = df_merged.groupby("ent")["crh04_2"].mean().reset_index()

    # Sort the groups by the average in descending order and select the top 10
    df_sorted = df_grouped.sort_values("crh04_2", ascending=False).head(10)

    return df_sorted