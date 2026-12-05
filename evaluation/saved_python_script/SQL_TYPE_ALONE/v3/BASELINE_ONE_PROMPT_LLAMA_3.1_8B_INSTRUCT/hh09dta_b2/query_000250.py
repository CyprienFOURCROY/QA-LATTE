import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_in = tables["ii_in"]
    df_nna = tables["ii_nna"]

    # Filter households whose "State" is "Oaxaca"
    oaxaca_households = df_portad[df_portad["ent"] == 20]

    # Filter households whose "Feel safe at home?" is "Very safe" or "Safe"
    safe_households = oaxaca_households[oaxaca_households["vlh04"].isin([1, 2])]

    # Filter households whose "HHM owns/shares non-ag business" is "No"
    no_business_households = safe_households[safe_households["nna01"] == 2]

    # Compute the average "Age Interviewed"
    avg_age = no_business_households["edad"].mean()

    return pd.DataFrame({"average_age": [avg_age]})