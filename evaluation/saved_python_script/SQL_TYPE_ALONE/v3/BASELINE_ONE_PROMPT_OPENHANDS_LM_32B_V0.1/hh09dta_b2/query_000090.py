import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_crh = tables["ii_crh"]

    # Filter households with "Last 12 months money owed credit/loans" as "Value"
    crh_value = df_crh[df_crh["crh02_1"] == 1]

    # Merge with su table to get "HHM use a plot/land for showing/farming/vegetable" and "Expense in workers"
    merged_df = pd.merge(crh_value, df_su, on="folio", how="inner")

    # Filter out rows where "HHM use a plot/land for showing/farming/vegetable" is missing
    merged_df = merged_df[merged_df["su01"].notna()]

    # Group by "HHM use a plot/land for showing/farming/vegetable" and calculate the mean of "Expense in workers"
    result = merged_df.groupby("su01")["su237"].mean().reset_index()

    # Sort the results from highest to lowest average "Expense in workers"
    result = result.sort_values(by="su237", ascending=False)

    # Rename columns for clarity
    result.columns = ["use_plot_land", "average_expense_workers"]

    return result