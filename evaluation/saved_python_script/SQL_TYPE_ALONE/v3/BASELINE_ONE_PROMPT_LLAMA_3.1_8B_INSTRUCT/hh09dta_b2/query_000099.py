import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households for which the answer to "Last 12 months amount received pension?" is "Value in pesos"
    df_filtered = df_in[(df_in["in01e_1"] == 1) & (df_in["in01e_2"] != np.nan)]

    # Group by "State" and calculate the average total "Last 12 months amount received pension"
    df_grouped = df_filtered.groupby("in01e_1")["in01e_2"].mean().reset_index()

    # Replace missing values with 0
    df_grouped["in01e_2"] = df_grouped["in01e_2"].fillna(0)

    # Sort the results from highest to lowest average total "Last 12 months amount received pension"
    df_sorted = df_grouped.sort_values(by="in01e_2", ascending=False)

    return df_sorted