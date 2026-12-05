import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_inr"]
    df_su = tables["ii_su"]

    # Filter households whose "Last 12 months HHM produce/sell dairy food" is "Yes" and whose "Parcels/Owned Land" is "Yes"
    filtered_df = df_in[(df_in["inr02a"] == 1) & (df_in["su021"] == 1)]

    # Merge the filtered households with the portad and su tables
    merged_df = pd.merge(filtered_df, df_portad, on="folio")
    merged_df = pd.merge(merged_df, df_su, on="folio")

    # Compute the average "Expense in tractor rental" (ignoring missing values)
    avg_expense = merged_df["su235"].dropna().mean()

    # Filter households whose "Expense in tractor rental" is greater than the average
    filtered_df = merged_df[merged_df["su235"] > avg_expense]

    # Compute the average "Age Interviewed" (ignoring missing values)
    avg_age = filtered_df["edad"].dropna().mean()

    return pd.DataFrame({"average_age": [avg_age]})