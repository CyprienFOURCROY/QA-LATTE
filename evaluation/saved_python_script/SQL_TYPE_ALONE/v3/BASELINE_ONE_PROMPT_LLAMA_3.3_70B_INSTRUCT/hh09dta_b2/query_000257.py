import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_nna = tables["ii_nna"]
    df_su = tables["ii_su"]

    # Filter households whose "HHM use a plot/land for showing/farming/vegetable" is "Yes"
    df_su_filtered = df_su[df_su["su01"] == 1]

    # Compute average "Expense in chemical fertilizer" over all households whose "HHM use a plot/land for showing/farming/vegetable" is "Yes"
    avg_expense = df_su_filtered["su231"].mean(skipna=True)

    # Filter households whose "HHM owns/shares non-ag business" is "Yes"
    df_nna_filtered = df_nna[df_nna["nna01"] == 1]

    # Merge df_nna_filtered with df_su on "folio"
    df_merged = pd.merge(df_nna_filtered, df_su, on="folio")

    # Filter households whose "Expense in chemical fertilizer" is greater than the average
    df_merged_filtered = df_merged[df_merged["su231"] > avg_expense]

    # Sort df_merged_filtered by "Expense in chemical fertilizer" in descending order and select top 5 households
    df_top_5 = df_merged_filtered.sort_values(by="su231", ascending=False).head(5)

    # Select required columns
    result = df_top_5[["folio", "nna02", "su231"]]

    return result