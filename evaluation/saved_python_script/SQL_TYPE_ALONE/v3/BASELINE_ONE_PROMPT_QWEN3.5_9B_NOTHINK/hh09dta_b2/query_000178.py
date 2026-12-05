import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_se = tables["ii_se"]

    # Filter for "Entered force rob in HH: Yes, into the dwelling you currently live in"
    # This corresponds to vlh12a == 1.0
    mask_rob = df_vlh["vlh12a"] == 1.0

    # Filter for "Borrowed helped HH events"
    # This corresponds to se05_1a == 1.0
    mask_borrowed = df_se["se05_1a"] == 1.0

    # Combine masks
    combined_mask = mask_rob & mask_borrowed

    # Filter the portad table
    df_filtered = df_portad[combined_mask]

    # Group by State ('ent') and calculate average age ('edad')
    avg_age_by_state = df_filtered.groupby("ent")["edad"].mean().reset_index()
    avg_age_by_state.columns = ["ent", "avg_age"]

    # Calculate the overall average age of these households
    overall_avg_age = df_filtered["edad"].mean()

    # Filter states where average age is greater than the overall average
    result = avg_age_by_state[avg_age_by_state["avg_age"] > overall_avg_age]

    # Select only the 'ent' column for the final output as per the question's implication
    # The question asks "For each value of 'State'... what is the average 'Age Interviewed'"
    # So we return the state and the average age.
    result = result[["ent", "avg_age"]]

    return result