import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Extract tables
    portad = tables["ii_portad"]
    vlh = tables["ii_vlh"]
    in_table = tables["ii_in"]

    # Step 1: Filter for Jalisco (ent=14) and Age > 30
    # Jalisco state code is 14
    mask_base = (portad['ent'] == 14) & (portad['edad'] > 30)
    df_base = portad[mask_base].copy()

    # Step 2: Join with ii_vlh to get the security metric (vlh18a)
    df_base = df_base.merge(vlh, on='folio', how='left')

    # Step 3: Calculate the average vlh18a for the base group
    # .mean() ignores missing values by default
    avg_vlh18a = df_base['vlh18a'].mean()

    # Step 4: Filter for households with vlh18a greater than the average
    mask_high_risk = df_base['vlh18a'] > avg_vlh18a
    df_high_risk = df_base[mask_high_risk]

    # Step 5: Join with ii_in to get the target metric (in02a10)
    df_final = df_high_risk.merge(in_table, on='folio', how='left')

    # Step 6: Calculate the final averages
    # .mean() ignores missing values by default
    avg_age = df_final['edad'].mean()
    avg_in02a10 = df_final['in02a10'].mean()

    # Step 7: Return the result as a DataFrame
    return pd.DataFrame({
        "average_age": [avg_age],
        "average_in02a10": [avg_in02a10]
    })