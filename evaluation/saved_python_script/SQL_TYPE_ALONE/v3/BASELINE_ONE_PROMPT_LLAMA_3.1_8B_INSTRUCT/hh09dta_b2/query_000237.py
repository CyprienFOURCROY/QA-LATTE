import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_inr = tables["ii_inr"]
    df_crh = tables["ii_crh"]

    # Filter households that produce/sell dairy food
    df_dairy = df_inr[df_inr["inr02a"] == 1]

    # Filter households that have total debts + interests as "Value"
    df_value = df_crh[df_crh["crh04_1"] == 1]

    # Compute average total debts + interests
    avg_total_debts = df_value["crh04_2"].mean()

    # Filter households that have total debts + interests greater than the average
    df_result = df_dairy.merge(df_crh, on="folio")
    df_result = df_result[df_result["crh04_2"] > avg_total_debts]

    # Select required columns
    df_result = df_result[["folio", "crh04_2"]]

    return df_result