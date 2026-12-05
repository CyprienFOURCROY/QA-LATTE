import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Merge portad and ah tables on folio
    merged_df = pd.merge(df_portad, df_ah, on="folio")

    # Filter rows where HHM owns a living house
    filtered_df = merged_df[merged_df["ah03a"] == 1]

    # Group by state and count households
    grouped_df = filtered_df.groupby("ent").agg({
        "folio": "nunique",
        "edad": ["mean", "count"]
    }).reset_index()

    # Rename columns for clarity
    grouped_df.columns = ["state", "households_with_living_house", "average_age", "total_households"]

    # Filter states with at least 5 households
    valid_states = grouped_df[grouped_df["households_with_living_house"] >= 5]

    # Sort by number of households with living house in descending order
    sorted_df = valid_states.sort_values(by="households_with_living_house", ascending=False)

    # Get top 5 states
    result = sorted_df.head(5)

    return result