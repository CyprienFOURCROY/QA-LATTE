import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_se = tables["ii_se"]

    # Filter households in Oaxaca
    oaxaca_households = df_portad[df_portad["ent"] == 20]

    # Merge with crh table to get debt information
    merged_df = pd.merge(oaxaca_households, df_crh, on="folio")

    # Merge with se table to get crop loss information
    merged_df = pd.merge(merged_df, df_se, on="folio")

    # Calculate the average total debts + interests for households in Oaxaca
    avg_debt = merged_df["crh04_2"].mean()

    # Filter households where "Last 5 years HH: lost total crop" is either "Yes" or "No"
    filtered_df = merged_df[
        (merged_df["se01e"] == 1) | (merged_df["se01e"] == 3)
    ]

    # Filter households with total debts + interests greater than the average
    result_df = filtered_df[
        filtered_df["crh04_2"] > avg_debt
    ]

    # Select required columns
    result_df = result_df[["folio", "crh04_2", "se01e"]]
    
    # Map the values for "se01e" to "Yes" or "No"
    result_df["se01e"] = result_df["se01e"].map({1: "Yes", 3: "No"})

    return result_df