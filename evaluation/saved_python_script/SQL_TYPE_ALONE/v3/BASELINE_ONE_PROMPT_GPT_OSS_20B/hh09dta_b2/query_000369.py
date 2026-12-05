import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    # Compute average age per household
    household_avg = (
        df_portad
        .groupby("folio", as_index=False)["edad"]
        .mean()
        .rename(columns={"edad": "household_avg_age"})
    )
    # Get state per household (first occurrence)
    household_state = (
        df_portad
        .groupby("folio", as_index=False)["ent"]
        .first()
    )
    # Merge household average age with state
    household_info = household_avg.merge(household_state, on="folio", how="left")
    # Compute average household age per state
    state_avg = (
        household_info
        .groupby("ent", as_index=False)["household_avg_age"]
        .mean()
        .rename(columns={"household_avg_age": "average_age"})
    )
    # Sort by average age ascending
    result = state_avg.sort_values("average_age", ascending=True).reset_index(drop=True)
    return result