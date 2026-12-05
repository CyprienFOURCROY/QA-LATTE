import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_vlh = tables["ii_vlh"]
    df_inr = tables["ii_inr"]
    df_su = tables["ii_su"]

    # Filter households from Oaxaca
    oaxaca_households = df_portad[df_portad["ent"] == 20]

    # Filter households with valid "Total times entered rob house/business/parcel since 2005"
    valid_vlh = df_vlh[~df_vlh["vlh18a"].isnull()]

    # Filter households from Oaxaca with valid "Total times entered rob house/business/parcel since 2005"
    oaxaca_valid_vlh = oaxaca_households.merge(valid_vlh, on="folio")

    # Compute average "Total times entered rob house/business/parcel since 2005" for Oaxaca households
    avg_vlh18a = oaxaca_valid_vlh["vlh18a"].mean()

    # Filter households with "Total times entered rob house/business/parcel since 2005" greater than the average
    result = oaxaca_valid_vlh[oaxaca_valid_vlh["vlh18a"] > avg_vlh18a]

    # Select only "Household ID" and "Total times entered rob house/business/parcel since 2005"
    result = result[["folio", "vlh18a"]]

    return result