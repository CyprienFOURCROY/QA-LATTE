import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households whose "Last 12 months money owed credit/loans" is "Value"
    df_filtered = df_in[df_in["crh02_1"] == 1]

    # Merge with ii_portad to get "State" column
    df_merged = pd.merge(df_filtered, df_portad, on="folio")

    # Group by "State" and calculate average "Last 12 months money value in pesos owed credit/loans" and count households
    df_grouped = df_merged.groupby("ent")["crh02_2"].mean().reset_index()

    # Filter groups where average is greater than 10000
    df_filtered = df_grouped[df_grouped["crh02_2"] > 10000]

    # Sort by average in descending order and select top 10
    df_sorted = df_filtered.sort_values("crh02_2", ascending=False).head(10)

    # Calculate average "Last 12 months money value in pesos owed credit/loans" for each group
    df_sorted["average"] = df_sorted["crh02_2"] / df_sorted["crh02_2"].count()

    # Return the result
    return df_sorted