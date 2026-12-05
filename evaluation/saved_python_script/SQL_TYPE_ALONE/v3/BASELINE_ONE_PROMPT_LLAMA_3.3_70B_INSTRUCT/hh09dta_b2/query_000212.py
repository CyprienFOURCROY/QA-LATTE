import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_in = tables["ii_in"]
    df_nna = tables["ii_nna"]

    # Filter households whose "HHM owns/shares non-ag business" is "Yes"
    df_nna_filtered = df_nna[df_nna["nna01"] == 1]

    # Merge df_in and df_nna_filtered on "Household ID"
    df_merged = pd.merge(df_in, df_nna_filtered, on="folio")

    # Compute average "Amount received directly PROCAMPO" (ignoring missing values)
    avg_procampo = df_merged["in02a2"].dropna().mean()

    # Filter households whose "Amount received directly PROCAMPO" is greater than 0 and the average
    df_filtered = df_in[(df_in["in02a2"] > 0) & (df_in["in02a2"] > avg_procampo)]

    # Return "Household ID" and "Amount received directly PROCAMPO" for each household
    return df_filtered[["folio", "in02a2"]]