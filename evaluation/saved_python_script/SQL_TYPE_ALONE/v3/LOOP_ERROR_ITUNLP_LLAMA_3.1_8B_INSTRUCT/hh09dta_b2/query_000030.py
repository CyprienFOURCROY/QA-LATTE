import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_inr"]
    df_crh = tables["ii_crh"]

    # Filter households whose "Total debts + interests" is "Value"
    filtered_df = df_crh[df_crh["crh04_1"] == 1]

    # Compute "Value pesos total debts + interests" (ignoring missing values)
    avg_value_pesos_total_debts_interests = filtered_df["crh04_2"].dropna().mean()

    return pd.DataFrame(
        {"average_value_pesos_total_debts_interests": [avg_value_pesos_total_debts_interests]}
    )