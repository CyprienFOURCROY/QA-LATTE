import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_su = tables["ii_su"]
    df_in = tables["ii_in"]

    # Filter households whose "HHM use a plot/land for showing/farming/vegetable" is "Yes"
    df_su_filtered = df_su[df_su["su01"] == 1]

    # Compute average "Expense in chemical fertilizer" ignoring missing values
    avg_su233 = df_su_filtered["su233"].dropna().mean()

    # Filter households whose "HHM owns/shares non-ag business" is "Yes"
    df_nna_filtered = df_nna[df_nna["nna01"] == 1]

    # Merge filtered households with "Expense in chemical fertilizer" and "Last 12 months number non-ag business owned/shared"
    df_merged = pd.merge(df_nna_filtered, df_su_filtered[["folio", "su233"]], on="folio")

    # Filter households whose "Expense in chemical fertilizer" is greater than the average
    df_filtered = df_merged[df_merged["su233"] > avg_su233]

    # Sort households by "Expense in chemical fertilizer" in descending order
    df_sorted = df_filtered.sort_values(by="su233", ascending=False)

    # Return the top 5 households
    return df_sorted.head(5)[["folio", "nna02", "su233"]]