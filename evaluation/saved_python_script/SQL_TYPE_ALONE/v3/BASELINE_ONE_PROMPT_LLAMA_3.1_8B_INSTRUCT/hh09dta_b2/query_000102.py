import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_in = tables["ii_in"]

    # Filter households whose "State" is "Oaxaca" and whose "Last 12 months money owed credit/loans" is "Value" and whose "Value pesos total debts + interests" is greater than 0
    filtered_df = df_crh[
        (df_crh["crh02_1"] == 1) & 
        (df_crh["crh04_1"] == 1) & 
        (df_crh["crh04_2"] > 0) & 
        (df_crh["ent"] == 20)
    ]

    # Compute the average "Value pesos total debts + interests"
    avg_crh04_2 = filtered_df["crh04_2"].mean()

    # Filter households whose "Value pesos total debts + interests" is greater than the average
    filtered_df = filtered_df[filtered_df["crh04_2"] > avg_crh04_2]

    # Sort the households by "Value pesos total debts + interests" in descending order
    filtered_df = filtered_df.sort_values(by="crh04_2", ascending=False)

    # Select only the "Household ID" and "Value pesos total debts + interests" columns
    result_df = filtered_df[["folio", "crh04_2"]]

    return result_df