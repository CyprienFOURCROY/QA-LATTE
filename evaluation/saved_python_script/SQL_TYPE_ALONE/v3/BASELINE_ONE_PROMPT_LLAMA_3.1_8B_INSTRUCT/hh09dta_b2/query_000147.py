import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_se = tables["ii_se"]

    # Filter households where "Entered force rob in HH: Yes, into the dwelling you currently live in" is "Yes, into the dwelling you currently live in"
    df_se_filtered = df_se[df_se["se12a_1"] == 1]

    # Filter households where "Total times entered rob house/business/parcel" is greater than 0
    df_se_filtered = df_se_filtered[df_se_filtered["vlh18"] > 0]

    # Compute the average "Total times entered rob house/business/parcel"
    avg_vlh18 = df_se_filtered["vlh18"].mean()

    # Filter households where "Total times entered rob house/business/parcel" is greater than the average
    df_se_filtered = df_se_filtered[df_se_filtered["vlh18"] > avg_vlh18]

    # Merge with ii_portad to get "Household ID", "State", and "Age Interviewed"
    df_merged = pd.merge(df_se_filtered, df_portad, on="folio")

    # Sort by "Total times entered rob house/business/parcel" in descending order
    df_merged = df_merged.sort_values(by="vlh18", ascending=False)

    # Select the top 5 households
    df_merged = df_merged.head(5)

    # Select the required columns
    df_merged = df_merged[["folio", "se12a_1", "vlh18", "ent", "edad"]]

    return df_merged