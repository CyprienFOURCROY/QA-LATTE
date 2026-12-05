import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_nna = tables["ii_nna"]

    # Filter households whose "HHM use a plot/land for showing/farming/vegetable" is "Yes" and whose "HHM owns/shares non-ag business" is "No"
    filtered_df = df_su[df_su["su01"] == 1].merge(df_nna, on="folio")[df_nna["nna01"] == 2]

    # Group by "State" and calculate average "Expense in workers" and count of households
    grouped_df = filtered_df.groupby("ent")[["su237"]].agg(["mean", "count"]).reset_index()

    # Rename columns for clarity
    grouped_df = grouped_df.rename(columns={"mean": "average_expense_in_workers", "count": "number_of_households"})

    # Filter households with average "Expense in workers" at least 2000 and with at least 50 households
    filtered_grouped_df = grouped_df[grouped_df["average_expense_in_workers"] >= 2000].groupby("ent")["number_of_households"].sum().reset_index()

    # Filter households with at least 50 households
    filtered_grouped_df = filtered_grouped_df[filtered_grouped_df["number_of_households"] >= 50]

    # Sort by average "Expense in workers" in descending order
    sorted_df = filtered_grouped_df.sort_values(by="average_expense_in_workers", ascending=False)

    return sorted_df