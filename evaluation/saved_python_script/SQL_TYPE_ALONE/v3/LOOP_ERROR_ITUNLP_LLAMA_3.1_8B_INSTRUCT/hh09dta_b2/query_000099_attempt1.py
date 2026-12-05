import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households for which the answer to "Last 12 months amount received pension?" is "Value in pesos"
    df_filtered = df_in[df_in["in01e_1"] == 1]

    # Group by "State" and calculate the average total "Last 12 months amount received pension" (missing values count as 0)
    df_grouped = df_filtered.groupby("in01e_1")["in01e_2"].transform(lambda x: x.fillna(0).mean())

    # List the averages from the highest to the lowest
    df_sorted = df_grouped.sort_values(ascending=False).reset_index()

    # Select only the "State" and "average total" columns
    df_result = df_sorted[["in01e_1", "in01e_2"]]

    return df_result