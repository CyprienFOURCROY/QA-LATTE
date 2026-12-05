import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_crh = tables["ii_crh"]
    df_se = tables["ii_se"]

    # Filter households whose "State" is "Oaxaca"
    oaxaca_households = df_portad[df_portad["ent"] == 20]

    # Filter households whose "Last 5 years HH: lost total crop" is "Yes" or "No"
    lost_crop_households = df_se[(df_se["se01e"] == 1) | (df_se["se01e"] == 3)]

    # Merge the two filters
    merged_households = pd.merge(oaxaca_households, lost_crop_households, on="folio")

    # Filter households whose "Value pesos total debts + interests" is greater than the average
    # Compute the average "Value pesos total debts + interests" over all households whose "State" is "Oaxaca"
    # and whose "Last 5 years HH: lost total crop" is "Yes" or "No"
    avg_debts = merged_households["crh04_2"].mean()

    # Filter households whose "Value pesos total debts + interests" is greater than the average
    high_debts_households = merged_households[merged_households["crh04_2"] > avg_debts]

    # Select the desired columns
    result = high_debts_households[["folio", "crh04_2", "se01e"]]

    return result