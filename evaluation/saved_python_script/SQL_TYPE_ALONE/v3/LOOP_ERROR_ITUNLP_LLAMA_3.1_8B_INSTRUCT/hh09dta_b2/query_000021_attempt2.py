import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_inr"]
    df_vlh = tables["ii_vlh"]

    # Filter households where "Feel safe at home?" is "Unsafe"
    unsafe_households = df_portad[df_portad["vlh04"] == 3]

    # Merge with ii_inr table to get the "State" column
    merged_df = pd.merge(unsafe_households, df_in, on="folio")

    # Merge with ii_vlh table to get the "State" column
    merged_df = pd.merge(merged_df, df_vlh, on="folio")

    # Group by "State" and count the number of households
    state_counts = merged_df.groupby("ent").size().reset_index(name="count")

    # Filter to include only states with more than 5 households
    filtered_df = state_counts[state_counts["count"] > 5]

    # Sort the result by the count in descending order
    result = filtered_df.sort_values(by="count", ascending=False)

    return result