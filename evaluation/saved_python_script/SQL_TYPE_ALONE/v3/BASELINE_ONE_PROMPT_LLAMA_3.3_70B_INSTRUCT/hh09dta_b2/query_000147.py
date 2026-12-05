import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_vlh = tables["ii_vlh"]
    df_portad = tables["ii_portad"]

    # Filter households where "Entered force rob in HH: Yes, into the dwelling you currently live in" is "Yes, into the dwelling you currently live in"
    df_vlh_filtered = df_vlh[df_vlh["vlh12a"] == 1]

    # Compute average "Total times entered rob house/business/parcel" over all households whose "Total times entered rob house/business/parcel" is greater than 0
    avg_vlh18 = df_vlh[df_vlh["vlh18"] > 0]["vlh18"].mean()

    # Filter households where "Total times entered rob house/business/parcel" is greater than the average
    df_vlh_filtered = df_vlh_filtered[df_vlh_filtered["vlh18"] > avg_vlh18]

    # Merge with ii_portad table
    df_merged = pd.merge(df_vlh_filtered, df_portad, on="folio")

    # Select top 5 households with the highest "Total times entered rob house/business/parcel"
    df_top_5 = df_merged.nlargest(5, "vlh18")[["folio", "vlh12a", "vlh18", "ent", "edad"]]

    return df_top_5