import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_vlh = tables["ii_vlh"]

    # Filter households where "Feel safe at home?" is "Unsafe" or "Very unsafe" and "Last 12 months received Liconsa Milk?" is "Yes"
    filtered_df = df_vlh[(df_vlh["vlh04"] == 3) | (df_vlh["vlh04"] == 4)].merge(df_in, on="folio")

    # Count the number of households for each "State"
    state_counts = filtered_df["ent"].value_counts().reset_index()
    state_counts.columns = ["State", "Number of Households"]

    # Filter states with at least 100 households
    filtered_state_counts = state_counts[state_counts["Number of Households"] >= 100]

    # Merge the filtered state counts with the original state counts to get the number of households that match the condition
    merged_state_counts = filtered_state_counts.merge(
        state_counts, on="State", suffixes=("_total", "_match")
    )

    # Calculate the number of households that match the condition
    merged_state_counts["Number of Matched Households"] = merged_state_counts["Number of Matched Households"] / merged_state_counts["Number of Households"] * merged_state_counts["Number of Households"]

    # Return the top 5 states with the highest number of matched households
    return merged_state_counts.nlargest(5, "Number of Matched Households")[["State", "Number of Matched Households"]]