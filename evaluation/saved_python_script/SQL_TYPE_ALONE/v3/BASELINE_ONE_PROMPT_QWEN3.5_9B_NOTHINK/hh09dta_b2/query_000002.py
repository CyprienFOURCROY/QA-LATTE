import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_vlh = tables["ii_vlh"]

    # Filter households where "Do you know family/friend who has been robbed house/business in the last 5 years?" is "Yes"
    # This corresponds to vlh08a == 1.0
    mask_robbed_5y = df_vlh["vlh08a"] == 1.0
    df_filtered = df_vlh[mask_robbed_5y].copy()

    # Compute the average "Age in which he arrived in house?" (vlh03) for these households, ignoring missing values
    avg_age_arrived = df_filtered["vlh03"].mean()

    # Filter households where "Feel safe at home?" (vlh04) is "Unsafe" (3) or "Very unsafe" (4)
    mask_unsafe = (df_vlh["vlh04"] == 3.0) | (df_vlh["vlh04"] == 4.0)
    df_unsafe = df_vlh[mask_unsafe].copy()

    # Filter households where "Age in which he arrived in house?" (vlh03) is less than the computed average
    mask_young = df_vlh["vlh03"] < avg_age_arrived

    # Combine conditions
    final_mask = mask_unsafe & mask_young
    df_result = df_vlh[final_mask].copy()

    # Select required columns: Household ID (folio), Feel safe at home? (vlh04), Age in which he arrived in house? (vlh03)
    df_output = df_result[["folio", "vlh04", "vlh03"]]

    return df_output