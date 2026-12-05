import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]

    # Filter households where "Value electronic device?" is "Yes" and "Value electronic device" is greater than 0
    filtered_ah = df_ah[(df_ah["ah04e_1"] == 1) & (df_ah["ah04e_2"] > 0)]

    # Merge with portad table to get state information
    merged_df = pd.merge(filtered_ah, df_portad[["folio", "ent"]], on="folio")

    # Group by state and calculate average value of electronic devices and count of households
    grouped = merged_df.groupby("ent").agg({
        "ah04e_2": ["mean", "count"]
    }).reset_index()

    # Rename columns for clarity
    grouped.columns = ["state", "avg_value", "household_count"]

    # Filter states with at least 3 households and average value greater than 1000
    filtered_grouped = grouped[(grouped["household_count"] >= 3) & (grouped["avg_value"] > 1000)]

    # Sort by average value in descending order
    sorted_grouped = filtered_grouped.sort_values(by="avg_value", ascending=False)

    # Get the top 10 states
    result = sorted_grouped.head(10)

    return result