import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_nna = tables["ii_nna"]

    # Filter households whose "Total debts + interests" is "Value"
    df_crh_value = df_crh[df_crh["crh04_1"] == 1]

    # Filter households whose "HHM owns/shares non-ag business" is "Yes"
    df_crh_value_yes = df_crh_value[df_crh_value["folio"].isin(df_nna[df_nna["nna01"] == 1]["folio"])]

    # Filter households whose "HHM owns/shares non-ag business" is "No"
    df_crh_value_no = df_crh_value[df_crh_value["folio"].isin(df_nna[df_nna["nna01"] == 2]["folio"])]

    # Compute average "Value pesos total debts + interests" for households whose "HHM owns/shares non-ag business" is "No"
    avg_crh04_2_no = df_crh_value_no["crh04_2"].mean()

    # Filter households whose "Value pesos total debts + interests" is greater than the average
    df_crh_value_yes_high = df_crh_value_yes[df_crh_value_yes["crh04_2"] > avg_crh04_2_no]

    # Select required columns
    result = df_crh_value_yes_high[["folio", "crh04_2", "nna01"]]

    return result