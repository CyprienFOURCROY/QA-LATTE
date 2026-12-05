import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households with "Amount received directly Other Government Program" > 0
    filtered_households = df_in[df_in["in02a10"] > 0]["folio"].unique()

    # Get the corresponding rows from df_portad
    filtered_portad = df_portad[df_portad["folio"].isin(filtered_households)]

    # Group by state and calculate average age and count
    result = (
        filtered_portad
        .groupby("ent")
        .agg({"edad": ["mean", "count"]})
        .reset_index()
    )

    # Rename columns for clarity
    result.columns = ["state", "average_age", "household_count"]

    # Filter states with average age > 35
    result = result[result["average_age"] > 35]

    # Sort by average age in descending order and get top 5
    result = result.sort_values(by="average_age", ascending=False).head(5)

    return result