import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_crh = tables["ii_crh"]

    # Filter households where "Feel safe at home?" is "Unsafe" or "Very unsafe"
    unsafe_households = df_vlh[df_vlh["vlh04"].isin([3, 4])]["folio"]

    # Filter households where "Last 12 months money owed credit/loans" is "Value"
    debt_households = df_crh[df_crh["crh02_1"] == 1]["folio"]

    # Find households that meet both conditions
    target_households = unsafe_households.intersection(debt_households)

    # Get the corresponding rows from df_portad
    target_rows = df_portad[df_portad["folio"].isin(target_households)]

    # Group by state and calculate the average age
    result = target_rows.groupby("ent")["edad"].mean().reset_index()

    # Sort by average age in descending order and get the top 10
    result = result.sort_values(by="edad", ascending=False).head(10)

    # Rename columns for clarity
    result.columns = ["state", "average_age"]

    return result