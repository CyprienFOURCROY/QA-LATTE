import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # Filter households where "Feel safe at home?" is "Unsafe" or "Very unsafe"
    unsafe_households = df_vlh[df_vlh["vlh04"].isin([3, 4])]["folio"]

    # Get the corresponding portad data for these households
    unsafe_portad = df_portad[df_portad["folio"].isin(unsafe_households)]

    # Group by state and calculate the average age and count of households
    result = (
        unsafe_portad
        .groupby("ent")
        .agg({"edad": ["mean", "count"]})
        .reset_index()
    )

    # Rename columns for clarity
    result.columns = ["state", "average_age", "household_count"]

    # Filter states with at least 20 households
    result = result[result["household_count"] >= 20]

    # Sort by average age in descending order
    result = result.sort_values(by="average_age", ascending=False)

    # Take the top 5 states
    result = result.head(5)

    return result