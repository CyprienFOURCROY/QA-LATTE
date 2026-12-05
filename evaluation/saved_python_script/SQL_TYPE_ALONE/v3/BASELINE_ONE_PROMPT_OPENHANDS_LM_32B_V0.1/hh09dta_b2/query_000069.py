import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_crh = tables["ii_crh"]

    # Filter households where "Last 5 years HH: lost viv/neg natural disaster" is "Yes"
    disaster_households = df_se[df_se["se01d"] == 1]["folio"].unique()

    # Get the relevant rows from portad and crh tables
    disaster_portad = df_portad[df_portad["folio"].isin(disaster_households)]
    disaster_crh = df_crh[df_crh["folio"].isin(disaster_households)]

    # Merge the filtered dataframes on folio
    merged_df = pd.merge(disaster_portad, disaster_crh, on="folio")

    # Calculate the average "Value pesos total debts + interests" per state
    result = (
        merged_df
        .groupby("ent")
        .agg({"crh04_2": "mean"})
        .reset_index()
        .rename(columns={"crh04_2": "average_debt"})
    )

    # Sort by average debt in descending order and get the top 10 states
    result = result.sort_values(by="average_debt", ascending=False).head(10)

    return result