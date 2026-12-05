import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_crh = tables["ii_crh"]
    df_inr = tables["ii_inr"]

    # Filter households whose "HHM owns/shares non-ag business" is "Yes"
    df_nna_yes = df_nna[df_nna["nna01"] == 1]

    # Compute average "Value pesos total debts + interests" for these households
    avg_crh04_2 = df_nna_yes.merge(df_crh, on="folio")["crh04_2"].mean()

    # Filter households whose "Last 12 months HHM produce/sell meat" is "Yes"
    df_inr_yes_meat = df_inr[df_inr["inr02c"] == 1]

    # Filter households whose "Value pesos total debts + interests" is greater than the average
    df_result = df_inr_yes_meat.merge(df_crh, on="folio")[df_crh["crh04_2"] > avg_crh04_2]

    # Select "Household ID" and "Value pesos total debts + interests"
    df_result = df_result[["folio", "crh04_2"]]

    return df_result