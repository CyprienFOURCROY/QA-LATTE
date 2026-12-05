import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_ah = tables["ii_ah"]

    # Filter households that own a living house
    households_with_house = df_ah[df_ah["ah03a"] == 1.0]["folio"].unique()

    # Filter households with total debts + interests greater than 5000
    households_with_debt = df_crh[
        (df_crh["crh04_1"] == 1.0) & (df_crh["crh04_2"] > 5000)
    ]["folio"].unique()

    # Get common households that meet both conditions
    target_households = set(households_with_house).intersection(set(households_with_debt))

    # Filter portad table for target households
    filtered_portad = df_portad[df_portad["folio"].isin(target_households)]

    # Group by state and calculate average age
    result = (
        filtered_portad
        .groupby("ent")
        .agg({"edad": "mean"})
        .reset_index()
        .rename(columns={"edad": "average_age"})
    )

    # Sort by average age in descending order and get top 5 states
    result = result.sort_values(by="average_age", ascending=False).head(5)

    return result