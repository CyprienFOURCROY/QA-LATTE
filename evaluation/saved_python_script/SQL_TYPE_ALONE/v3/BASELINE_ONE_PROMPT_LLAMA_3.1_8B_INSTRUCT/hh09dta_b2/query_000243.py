import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_vlh = tables["ii_vlh"]
    df_su = tables["ii_su"]
    df_se = tables["ii_se"]

    # Filter households where "Feel safe at home?" is "Unsafe" or "Very unsafe"
    unsafe_households = df_vlh[(df_vlh["vlh04"] == 3) | (df_vlh["vlh04"] == 4)]

    # Filter households where "Last 5 years HH: dead HHM" is "Yes"
    dead_hhm_households = unsafe_households[unsafe_households["vlh01a"] == 1]

    # Merge the two filters
    filtered_households = pd.merge(df_portad, dead_hhm_households[["folio"]], on="folio")

    # Filter households where "Age Interviewed" is not NaN
    filtered_households = filtered_households[~filtered_households["edad"].isna()]

    # Compute the average "Age Interviewed"
    avg_age = filtered_households["edad"].mean()

    # Return the result as a one-row DataFrame
    return pd.DataFrame({"average_age": [avg_age]})