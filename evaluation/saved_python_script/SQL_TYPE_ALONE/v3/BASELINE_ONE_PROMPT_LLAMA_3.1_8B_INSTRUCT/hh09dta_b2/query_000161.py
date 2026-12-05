import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Filter households whose "How much money has the household paid in the last 12 months" is "Value"
    df_filtered = df_crh[df_crh["crh03_1"] == 1]

    # Group by "State" and calculate total "Value money paid in pesos last 12 months" (missing values count as 0)
    df_grouped = df_filtered.groupby("ent")["crh03_2"].sum().reset_index()

    # Filter groups where total "Value money paid in pesos last 12 months" is at least 50000
    df_filtered_groups = df_grouped[df_grouped["crh03_2"] >= 50000]

    # Sort groups by total "Value money paid in pesos last 12 months" in descending order
    df_sorted = df_filtered_groups.sort_values("crh03_2", ascending=False)

    # Select top 5 groups
    df_top_5 = df_sorted.head(5)

    # Return the top 5 groups
    return df_top_5