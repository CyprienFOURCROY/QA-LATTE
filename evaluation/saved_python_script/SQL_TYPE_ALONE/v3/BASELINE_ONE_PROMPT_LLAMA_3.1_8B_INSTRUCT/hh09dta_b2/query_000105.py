import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_ah = tables["ii_ah"]

    # Filter households
    filtered_df = df_portad[
        (df_portad["ent"] == 20)
        & (df_crh["crh04_2"] > 0)
        & (df_ah["ah04n_2"] > 0)
        & (df_portad["edad"] >= 30)
    ]

    # Group by state and calculate average total debts + interests
    grouped_df = filtered_df.groupby("ent")["crh04_2"].mean().reset_index()

    # Sort by average total debts + interests in descending order
    sorted_df = grouped_df.sort_values("crh04_2", ascending=False)

    # Select top 10 states
    top_10_df = sorted_df.head(10)

    return top_10_df