import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_vlh = tables["ii_vlh"]

    # Filter households from Oaxaca
    oaxaca_households = df_portad[df_portad["ent"] == 20]

    # Compute average total times entered rob house/business/parcel
    avg_total_times_entered = oaxaca_households["vlh18"].dropna().mean()

    # Filter households with total times entered rob house/business/parcel greater than average
    households_to_keep = oaxaca_households[oaxaca_households["vlh18"] > avg_total_times_entered]

    # Select required columns
    result = households_to_keep[["folio", "ent", "edad", "vlh18", "vlh04"]]

    return result