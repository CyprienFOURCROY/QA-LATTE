import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_ah = tables["ii_ah"]

    # Households that borrowed
    borrowed_folios = df_se.loc[df_se["se05_1a"] == 1, "folio"].unique()

    # Electronic device ownership
    ah_elec = df_ah.loc[df_ah["ah04e_1"] == 1, ["folio", "ah04e_2"]]
    ah_elec = ah_elec[ah_elec["folio"].isin(borrowed_folios)]

    # Sum value per household
    household_value = ah_elec.groupby("folio", as_index=False)["ah04e_2"].sum()
    household_value.rename(columns={"ah04e_2": "value_electronic_device"}, inplace=True)

    # Merge with state information
    merged = household_value.merge(df_portad[["folio", "ent"]], on="folio", how="inner")

    # Average per state
    state_avg = merged.groupby("ent", as_index=False)["value_electronic_device"].mean()
    state_avg.rename(columns={"value_electronic_device": "average_value_electronic_device"}, inplace=True)

    # Overall average of state averages
    overall_avg = state_avg["average_value_electronic_device"].mean()

    # Filter states with higher than overall average
    result = state_avg[state_avg["average_value_electronic_device"] > overall_avg]
    result = result.sort_values("average_value_electronic_device", ascending=False).reset_index(drop=True)

    return result