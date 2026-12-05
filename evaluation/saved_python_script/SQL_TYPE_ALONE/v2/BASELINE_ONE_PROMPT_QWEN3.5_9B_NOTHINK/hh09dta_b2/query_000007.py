import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_vlh = tables["ii_vlh"]

    # Map state code to name
    state_map = {
        20: "Oaxaca"
    }

    # Filter for Oaxaca and Age >= 18
    df_filtered = df_portad[
        (df_portad["ent"] == 20) & (df_portad["edad"] >= 18)
    ].merge(df_nna, on="folio", how="inner")

    # Calculate the average "Total times entered rob house/business/parcel since 2005"
    # for households where "HHM owns/shares non-ag business" is "Yes" (nna01 == 1)
    # ignoring missing values.
    df_yes = df_filtered[df_filtered["nna01"] == 1]
    avg_rob_since_2005 = df_yes["vlh13a"].dropna().mean()

    # Filter for households where "HHM owns/shares non-ag business" is "No" (nna01 == 3)
    # and "Total times entered rob house/business/parcel since 2005" >= avg_rob_since_2005
    df_target = df_filtered[
        (df_filtered["nna01"] == 3) & (df_filtered["vlh13a"] >= avg_rob_since_2005)
    ]

    # Sort by "Total times entered rob house/business/parcel since 2005" descending
    # and take the top 50
    result = df_target.sort_values(by="vlh13a", ascending=False).head(50)

    # Select required columns and rename
    result = result[["folio", "vlh13a", "nna01"]].copy()
    result.columns = ["Household ID", "Total times entered rob house/business/parcel since 2005", "HHM owns/shares non-ag business"]

    return result