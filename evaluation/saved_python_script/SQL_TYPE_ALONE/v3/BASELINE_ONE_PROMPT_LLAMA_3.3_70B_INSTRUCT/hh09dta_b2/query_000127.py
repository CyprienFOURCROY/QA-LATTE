import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_nna = tables["ii_nna"]
    df_crh = tables["ii_crh"]
    df_inr = tables["ii_inr"]

    # Filter households whose "HHM owns/shares non-ag business" is "Yes"
    df_nna_yes = df_nna[df_nna["nna01"] == 1]

    # Merge df_nna_yes with df_crh on "Household ID"
    df_nna_crh = pd.merge(df_nna_yes, df_crh, on="folio")

    # Compute average "Value pesos total debts + interests" over all households whose "HHM owns/shares non-ag business" is "Yes"
    avg_debts = df_nna_crh["crh04_2"].dropna().mean()

    # Filter households whose "Last 12 months HHM produce/sell meat" is "Yes"
    df_inr_yes = df_inr[df_inr["inr02c"] == 1]

    # Merge df_inr_yes with df_crh on "Household ID"
    df_inr_crh = pd.merge(df_inr_yes, df_crh, on="folio")

    # Filter households whose "Value pesos total debts + interests" is greater than the average
    df_result = df_inr_crh[df_inr_crh["crh04_2"].dropna() > avg_debts]

    # Return "Household ID" and "Value pesos total debts + interests" for each household
    return df_result[["folio", "crh04_2"]].dropna()