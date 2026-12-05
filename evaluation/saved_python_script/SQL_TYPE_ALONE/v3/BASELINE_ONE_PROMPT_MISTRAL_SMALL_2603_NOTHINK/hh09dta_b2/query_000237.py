import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_crh = tables["ii_crh"]

    # Filter households where "Last 12 months HHM produce/sell dairy food" is "Yes"
    dairy_producers = df_inr[df_inr["inr02a"] == 1.0]

    # Merge with portad to get household IDs
    merged_dairy = pd.merge(dairy_producers, df_portad, on="folio")

    # Filter households where "Total debts + interests" is "Value"
    debts_with_value = df_crh[df_crh["crh04_1"] == 1.0]

    # Calculate average "Value pesos total debts + interests" for these households
    avg_debt = debts_with_value["crh04_2"].mean()

    # Filter households where debt value is greater than average
    high_debt_households = debts_with_value[debts_with_value["crh04_2"] > avg_debt]

    # Merge with dairy producers to get households meeting both conditions
    result = pd.merge(merged_dairy, high_debt_households, on="folio")

    # Select required columns
    final_result = result[["folio", "crh04_2"]].rename(columns={"folio": "Household ID", "crh04_2": "Value pesos total debts + interests"})

    return final_result