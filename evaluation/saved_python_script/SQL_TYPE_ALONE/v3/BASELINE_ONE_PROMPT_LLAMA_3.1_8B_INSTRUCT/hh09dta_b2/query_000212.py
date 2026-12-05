import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_nna = tables["ii_nna"]

    # Filter households whose "HHM owns/shares non-ag business" is "Yes"
    df_nna_yes = df_nna[df_nna["nna01"] == 1]

    # Compute average "Amount received directly PROCAMPO" over these households
    avg_procampo = df_nna_yes["nna02"].mean()

    # Filter households whose "Amount received directly PROCAMPO" is greater than 0
    df_in_procampo = df_in[df_in["in02a2"] > 0]

    # Filter households whose "Amount received directly PROCAMPO" is greater than the average
    df_in_procampo_filtered = df_in_procampo[df_in_procampo["in02a2"] > avg_procampo]

    # Select "Household ID" and "Amount received directly PROCAMPO"
    result = df_in_procampo_filtered[["folio", "in02a2"]]

    return result