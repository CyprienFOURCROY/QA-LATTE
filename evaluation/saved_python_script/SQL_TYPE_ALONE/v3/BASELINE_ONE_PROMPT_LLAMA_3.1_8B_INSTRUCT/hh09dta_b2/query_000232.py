import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]

    # Filter households whose "State" is "Oaxaca"
    oaxaca_households = df_portad[df_portad["ent"] == 20]

    # Filter households whose "HHM owns/shares non-ag business" is "Yes"
    business_households = df_nna[(df_nna["nna01"] == 1) & (df_nna["folio"].isin(oaxaca_households["folio"]))]
    oaxaca_business_households = oaxaca_households.merge(business_households, on="folio")

    # Compute average "Value living house" for households whose "HHM owns/shares non-ag business" is "Yes"
    avg_value_living_house = oaxaca_business_households["ah04a_2"].dropna().mean()

    # Filter households whose "Value living house" is greater than the average
    high_value_households = oaxaca_business_households[oaxaca_business_households["ah04a_2"] > avg_value_living_house]

    # Sort households by "Value living house" in descending order
    high_value_households = high_value_households.sort_values(by="ah04a_2", ascending=False)

    # Select the top 4 households
    top_4_households = high_value_households.head(4)

    # Return the "Household ID" and "Value living house" for the top 4 households
    return top_4_households[["folio", "ah04a_2"]]