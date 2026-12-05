import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter out missing values for "Amount received directly Other Government Program"
    df_in_filtered = df_in[~df_in["in02a10"].isna()]

    # Group by "State" and find the maximum of "Amount received directly Other Government Program"
    max_values = df_in_filtered.groupby("in03a")["in02a10"].max().reset_index()

    # Map "State" values to their corresponding names
    state_map = {
        1: "Yes",
        3: "No",
        8: "DK"
    }
    max_values["State"] = max_values["in03a"].map(state_map)

    # Sort by maximum value in descending order and select the top 5
    max_values = max_values.sort_values(by="in02a10", ascending=False).head(5)

    return max_values