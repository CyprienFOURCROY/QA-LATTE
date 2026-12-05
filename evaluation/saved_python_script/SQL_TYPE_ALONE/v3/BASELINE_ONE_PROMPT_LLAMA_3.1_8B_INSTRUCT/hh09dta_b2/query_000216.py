import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]

    # Filter households for which the answer to "HHM owns living house?" is "No"
    no_hhm_own_house = df_ah[df_ah["ah03a"] == 3]

    # Merge with ii_portad to get the "State" column
    no_hhm_own_house = pd.merge(no_hhm_own_house, df_portad, on="folio")

    # Filter out missing values in "Value electronic device"
    no_hhm_own_house = no_hhm_own_house[~np.isnan(no_hhm_own_house["ah04e_2"])]

    # Group by "State" and calculate the average "Value electronic device"
    avg_electronic_device = no_hhm_own_house.groupby("ent")["ah04e_2"].mean().reset_index()

    # Filter out averages less than or equal to 500
    avg_electronic_device = avg_electronic_device[avg_electronic_device["ah04e_2"] > 500]

    # Sort by average "Value electronic device" in descending order
    avg_electronic_device = avg_electronic_device.sort_values("ah04e_2", ascending=False)

    return avg_electronic_device