import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Filter households for which the answer to "HHM owns motor vehicle?" is "Yes"
    df_ah_filtered = df_ah[df_ah["ah03d"] == 1]

    # Filter households for which the answer to "HHM owns motor vehicle?" is "Yes" and "State" is not 8 (DK)
    df_ah_filtered = df_ah_filtered[df_ah_filtered["ent"] != 8]

    # Group by "State" and calculate the average "Age Interviewed" for each group
    df_ah_grouped = df_ah_filtered.groupby("ent")["edad"].mean().reset_index()

    # Sort the groups by average "Age Interviewed" in descending order
    df_ah_grouped = df_ah_grouped.sort_values(by="edad", ascending=False)

    # Select the top 5 groups with the highest average "Age Interviewed"
    df_ah_grouped = df_ah_grouped.head(5)

    # Return the top 5 groups with the highest average "Age Interviewed"
    return df_ah_grouped