import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # Filter households where the answer to "Feel safe at home?" is "Unsafe" or "Very unsafe"
    unsafe_households = df_portad[(df_portad["vlh01m"] == 3) | (df_portad["vlh01m"] == 4)]

    # Filter households where the answer to "Do you know family/friend who has been robbed house/business in the last 5 years?" is "Yes"
    robbed_households = df_vlh[df_vlh["vlh08a"] == 1]

    # Compute the average "Age in which he arrived in house?" for the robbed households
    avg_age = np.mean(robbed_households["vlh03"])

    # Filter households where the answer to "Feel safe at home?" is "Unsafe" or "Very unsafe" and whose "Age in which he arrived in house?" is less than the average
    result = unsafe_households[(unsafe_households["vlh03"] < avg_age) & (~unsafe_households["vlh03"].isnull())]

    # Select the required columns
    result = result[["folio", "vlh01m", "vlh03"]]

    return result