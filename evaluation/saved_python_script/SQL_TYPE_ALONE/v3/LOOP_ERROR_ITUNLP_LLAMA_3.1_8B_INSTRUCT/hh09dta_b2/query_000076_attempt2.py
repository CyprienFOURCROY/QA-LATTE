import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Filter rows where "HHM owns living house?" is 1 (Yes)
    df_ah_house = df_ah[df_ah["ah03a"] == 1]

    # Group by "State" and count the number of households
    state_counts = df_ah_house["ent"].value_counts().reset_index()
    state_counts.columns = ["State", "Count"]

    # Merge with the original "State" values
    state_counts = pd.merge(state_counts, df_portad[["ent", "folio"]], on="ent")

    # Group by "State" and count the number of households with a recorded "HHM owns living house?"
    state_counts = state_counts.groupby("State")["folio"].count().reset_index()

    # Filter rows where the count is at least 5
    state_counts = state_counts[state_counts["folio"] >= 5]

    # Sort by count in descending order
    state_counts = state_counts.sort_values("folio", ascending=False)

    # Select the top 5 rows
    state_counts = state_counts.head(5)

    # Merge with the original "State" values
    state_counts = pd.merge(state_counts, df_portad[["ent", "folio", "edad"]], on="ent")

    # Group by "State" and calculate the average "Age Interviewed"
    state_counts = state_counts.groupby("State")["edad"].mean().reset_index()

    # Merge with the count of households
    state_counts = pd.merge(state_counts, state_counts[["State", "folio"]], on="State", suffixes=("", "_count"))

    # Rename columns
    state_counts.columns = ["State", "Average Age", "Count"]

    # Select the required columns
    state_counts = state_counts[["State", "Count", "Average Age"]]

    return state_counts