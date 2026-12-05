import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Filter households for which the answer to "Feel safe at home?" is "Very safe" or "Safe"
    safe_households = df_portad[(df_portad["vlh04"] == 1) | (df_portad["vlh04"] == 2)]

    # Filter safe households for which "Last 12 months money owed credit/loans" is "Value"
    safe_value_households = safe_households[df_crh["crh04_1"] == 1]

    # Merge the two dataframes on "folio"
    merged_df = pd.merge(safe_value_households, df_crh, on="folio")

    # Group by "ent" and calculate the average "crh04_2" (ignoring missing values)
    avg_debts = merged_df.groupby("ent")["crh04_2"].mean().reset_index()

    # Sort the average debts in descending order and select the top 5
    top_5_debts = avg_debts.sort_values("crh04_2", ascending=False).head(5)

    return top_5_debts