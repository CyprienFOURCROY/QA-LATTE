import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_in = tables["ii_inr"]

    # Filter households whose "State" is "Oaxaca" and whose "Last 12 months money owed credit/loans" is "Value" and whose "Value pesos total debts + interests" is greater than 0
    filtered_df = df_portad.merge(df_crh, on="folio")
    filtered_df = filtered_df.merge(df_in, on="folio")
    filtered_df = filtered_df[(filtered_df["ent"] == 20) & (filtered_df["crh02_1"] == 1) & (filtered_df["crh04_2"] > 0)]

    # Compute the average "Value pesos total debts + interests"
    avg_crh04_2 = filtered_df["crh04_2"].mean()

    # Filter households whose "Value pesos total debts + interests" is greater than the average
    filtered_df = filtered_df[filtered_df["crh04_2"] > avg_crh04_2]

    # Sort the households by "Value pesos total debts + interests" in descending order
    filtered_df = filtered_df.sort_values(by="crh04_2", ascending=False)

    # Return the "Household ID" and "Value pesos total debts + interests"
    return filtered_df[["folio", "crh04_2"]]