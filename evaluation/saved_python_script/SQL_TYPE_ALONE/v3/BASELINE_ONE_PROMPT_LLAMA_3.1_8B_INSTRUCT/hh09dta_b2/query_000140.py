import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_nna = tables["ii_nna"]

    # Filter households where "Feel safe at home?" is "Very safe" and "HHM owns/shares non-ag business" is "Yes"
    safe_households = df_portad[df_portad["vlh04"] == 1]
    business_households = df_nna[df_nna["nna01"] == 1]
    safe_business_households = pd.merge(safe_households, business_households, on="folio")

    # Filter households where "Feel safe at home?" is "Very safe" and "HHM owns/shares non-ag business" is "Yes"
    safe_business_households = safe_business_households[safe_business_households["nna01"] == 1]

    # Filter households where "Feel safe at home?" is "Very safe" and "HHM owns/shares non-ag business" is "Yes"
    safe_business_households = safe_business_households[safe_business_households["vlh04"] == 1]

    # Count the number of interviewed persons for each household
    safe_business_households["count"] = safe_business_households.groupby("folio")["rel"].transform("count")

    # Calculate the average number of interviewed persons for each household
    average_count = safe_business_households.groupby("folio")["count"].mean().reset_index()

    # Return the average number of interviewed persons for each household
    return average_count