import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Filter households from Oaxaca
    oaxaca_households = df_portad[df_portad["ent"] == 20]

    # Filter households that own living house and have a value for living house
    living_households = df_ah[(df_ah["ah03a"] == 1) & (df_ah["ah04a_1"] != 8)]

    # Filter households from Oaxaca that own living house and have a value for living house
    oaxaca_living_households = oaxaca_households.merge(living_households[["folio", "ah04a_2"]], on="folio")

    # Filter households from Oaxaca that own living house and have a value for living house and produce/sell dairy food
    dairy_households = df_in[df_in["inr02a"] == 1]
    oaxaca_dairy_households = oaxaca_living_households.merge(dairy_households[["folio"]], on="folio")

    # Compute average value of living house for households from Oaxaca that own living house and produce/sell dairy food
    avg_value = oaxaca_dairy_households["ah04a_2"].mean()

    # Filter households from Oaxaca that own living house and have a value for living house and produce/sell dairy food and have a value for living house less than the average
    filtered_households = oaxaca_dairy_households[oaxaca_dairy_households["ah04a_2"] < avg_value]

    # Select required columns
    result = filtered_households[["folio", "edad", "ah04a_2"]]

    return result