import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Filter households whose "State" is "Oaxaca"
    oaxaca_households = df_portad[df_portad["ent"] == 20]

    # Filter households whose "Last 12 months money owed credit/loans" is "Value"
    value_households = df_crh[df_crh["crh02_1"] == 1]

    # Filter households whose "State" is "Oaxaca" from the value households
    oaxaca_value_households = value_households[value_households["folio"].isin(oaxaca_households["folio"])]

    # Compute the average "Last 12 months money value in pesos owed credit/loans" for the value households
    avg_value = oaxaca_value_households["crh02_2"].mean()

    # Filter households whose "Last 12 months money value in pesos owed credit/loans" is greater than the average
    high_value_households = oaxaca_value_households[oaxaca_value_households["crh02_2"] > avg_value]

    # Select the required columns
    result = high_value_households[["folio", "ent", "crh02_2"]]

    return result