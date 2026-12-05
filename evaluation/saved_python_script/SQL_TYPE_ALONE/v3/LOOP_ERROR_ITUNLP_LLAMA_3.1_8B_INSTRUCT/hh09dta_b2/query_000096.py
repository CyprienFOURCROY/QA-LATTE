import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Filter households for which the answer to "Feel safe at home?" is "Unsafe" or "Very unsafe".
    unsafe_households = tables["ii_vlh"][tables["ii_vlh"]["vlh04"] == 3]

    # Filter households for which the answer to "Feel safe at home?" is "Unsafe" or "Very unsafe".
    unsafe_households = unsafe_households[unsafe_households["ent"].isin([2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 25, 26, 28, 29, 30, 31, 32])]

    # Group by "State" and calculate the average "Age Interviewed" for each group.
    average_age_by_state = unsafe_households.groupby("ent")["edad"].mean().reset_index()

    # Sort the groups by the average "Age Interviewed" in descending order.
    average_age_by_state = average_age_by_state.sort_values(by="edad", ascending=False)

    # Select the top 5 groups with the highest average "Age Interviewed".
    top_5_groups = average_age_by_state.nlargest(5, "edad")

    # Return the top 5 groups.
    return top_5_groups