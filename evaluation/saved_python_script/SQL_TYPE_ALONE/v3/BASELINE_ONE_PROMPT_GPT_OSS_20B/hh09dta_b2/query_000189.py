import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    # Compute average age per household
    household_avg = (
        df_portad
        .groupby(["ent", "folio"], as_index=False)["edad"]
        .mean()
        .rename(columns={"edad": "household_avg_age"})
    )
    # Compute average of household averages per state
    state_avg = (
        household_avg
        .groupby("ent", as_index=False)["household_avg_age"]
        .mean()
        .rename(columns={"household_avg_age": "average_age"})
    )
    # Sort by average age ascending
    result = state_avg.sort_values("average_age").reset_index(drop=True)
    return result