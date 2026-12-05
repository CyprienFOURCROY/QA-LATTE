import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_ah = tables["ii_ah"]

    # Filter households where "HHM owns electronic device?" is "Yes"
    df_ah_filtered = df_ah[df_ah["ah03e"] == 1.0]

    # Merge df_portad and df_ah_filtered on "Household ID"
    df_merged = pd.merge(df_portad, df_ah_filtered, on="folio")

    # Calculate average "Age Interviewed" over all households
    avg_age = df_portad["edad"].mean()

    # Filter households where "Age Interviewed" is greater than the average
    df_merged_filtered = df_merged[df_merged["edad"] > avg_age]

    # Sort households by "Age Interviewed" in descending order
    df_merged_sorted = df_merged_filtered.sort_values(by="edad", ascending=False)

    # Select top 9 households
    df_top_9 = df_merged_sorted.head(9)

    # Merge df_top_9 with df_vlh on "Household ID"
    df_top_9_merged = pd.merge(df_top_9, df_vlh, on="folio")

    # Select required columns
    result = df_top_9_merged[["folio", "edad", "vlh04"]]

    # Rename columns
    result = result.rename(columns={"folio": "Household ID", "edad": "Age Interviewed", "vlh04": "Feel safe at home?"})

    return result