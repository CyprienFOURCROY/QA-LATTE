import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_se = tables["ii_se"]

    # Map state code to name
    state_map = {
        20: "Oaxaca"
    }

    # Filter for Oaxaca
    df_oaxaca = df_portad[df_portad["ent"] == 20].copy()

    # Merge with vlh and se on folio
    df_merged = df_oaxaca.merge(df_vlh, on="folio", how="inner")
    df_merged = df_merged.merge(df_se, on="folio", how="inner")

    # Condition 1: Do you know family/friend who has been robbed house/business in the last 5 years? is "Yes"
    # Column: vlh08a. Yes = 1
    mask_robbed = df_merged["vlh08a"] == 1

    # Condition 2: Last 5 years HH: lost viv/neg natural disaster is "No"
    # Column: se01d. No = 3
    mask_disaster = df_merged["se01d"] == 3

    # Calculate average age for the subset satisfying both conditions
    df_filtered = df_merged[mask_robbed & mask_disaster]
    avg_age_filtered = df_filtered["edad"].mean()

    # Condition 3: Age Interviewed > average age calculated above
    mask_age = df_merged["edad"] > avg_age_filtered

    # Final subset
    df_final = df_merged[mask_robbed & mask_disaster & mask_age]

    # Calculate the final average age
    final_avg_age = df_final["edad"].mean()

    return pd.DataFrame({"average_age": [final_avg_age]})