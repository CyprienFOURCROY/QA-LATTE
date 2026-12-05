import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Filter households that own a motor vehicle
    households_with_vehicle = df_ah[df_ah["ah03d"] == 1]["folio"].unique()

    # Get the corresponding portad data for these households
    filtered_portad = df_portad[df_portad["folio"].isin(households_with_vehicle)]

    # Group by state and calculate average age and count
    result = (
        filtered_portad
        .groupby("ent")
        .agg({"edad": ["mean", "count"]})
        .reset_index()
    )

    # Rename columns for clarity
    result.columns = ["state", "average_age", "household_count"]

    # Sort by average age in descending order and get top 5
    result = result.sort_values(by="average_age", ascending=False).head(5)

    return result