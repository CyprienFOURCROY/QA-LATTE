import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_crh = tables["ii_crh"]

    # Filter households whose "Last 12 months money owed credit/loans" is "Value"
    df_filtered = df_crh[df_crh["crh02_1"] == 1]

    # Merge with df_su to get "HHM use a plot/land for showing/farming/vegetable"
    df_merged = pd.merge(df_filtered, df_su, on="folio")

    # Filter out households with missing "HHM use a plot/land for showing/farming/vegetable"
    df_merged = df_merged.dropna(subset=["su01"])

    # Group by "HHM use a plot/land for showing/farming/vegetable" and calculate average "Expense in workers"
    df_grouped = df_merged.groupby("su01")["su237"].mean().reset_index()

    # Sort the result from highest to lowest average "Expense in workers"
    df_sorted = df_grouped.sort_values(by="su237", ascending=False)

    return df_sorted