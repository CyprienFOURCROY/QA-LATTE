import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_se = tables["ii_se"]

    # Filter for "Unsafe" or "Very unsafe" in vlh04
    # 3: Unsafe, 4: Very unsafe
    mask_vlh = (df_vlh["vlh04"] == 3) | (df_vlh["vlh04"] == 4)

    # Filter for "Yes" in se01a (Last 5 years HH: dead HHM)
    # 1: Yes
    mask_se = df_se["se01a"] == 1

    # Merge the two conditions on folio
    df_filtered = df_vlh[mask_vlh].merge(df_se[mask_se], on="folio", how="inner")

    # If no rows match, return empty dataframe with correct schema
    if df_filtered.empty:
        return pd.DataFrame({"average_age": [np.nan]})

    # Merge with portad to get 'edad'
    df_final = df_filtered.merge(df_portad, on="folio", how="inner")

    # Calculate average age
    avg_age = df_final["edad"].mean()

    return pd.DataFrame({"average_age": [avg_age]})