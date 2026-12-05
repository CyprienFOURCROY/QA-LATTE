import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_su = tables["ii_su"]

    # Filter households whose "HHM use a plot/land for showing/farming/vegetable" is "Yes"
    df_yes_plot = df_su[df_su["su01"] == 1]

    # Filter households whose "State" is "Oaxaca"
    df_oaxaca = df_portad[df_portad["ent"] == 20]

    # Filter households whose "Expense in chemical fertilizer" is not missing
    df_not_missing_fertilizer = df_yes_plot[~df_yes_plot["su231"].isna()]

    # Compute the average "Expense in chemical fertilizer" over all households whose "State" is "Oaxaca"
    avg_fertilizer = df_oaxaca["ent"].map({20: "Oaxaca"}).value_counts(normalize=True).loc["Oaxaca"].mean()

    # Filter households whose "Expense in chemical fertilizer" is greater than the average
    df_high_fertilizer = df_not_missing_fertilizer[df_not_missing_fertilizer["su231"] > avg_fertilizer]

    # Sort households by "Expense in chemical fertilizer" in descending order
    df_sorted = df_high_fertilizer.sort_values(by="su231", ascending=False)

    # Return the top 10 households
    return df_sorted.head(10)