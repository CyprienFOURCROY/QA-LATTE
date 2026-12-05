import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]

    # Filter households whose "State" is "Oaxaca"
    oaxaca_households = df_portad[df_portad["ent"] == 20]

    # Filter households whose "HHM owns living house?" is "Yes"
    yes_households = oaxaca_households[oaxaca_households["ah03a"] == 1]

    # Filter households whose "State" is "Distrito Federal" and "HHM owns living house?" is "Yes"
    df_dfdh = df_portad[(df_portad["ent"] == 9) & (df_portad["ah03a"] == 1)]

    # Compute average "Value living house" for households in "Distrito Federal"
    avg_value_dfdh = df_dfdh["ah04a_2"].dropna().mean()

    # Filter households whose "Value living house" is greater than the average
    greater_than_avg = yes_households[yes_households["ah04a_2"] > avg_value_dfdh]

    # Select required columns
    result = greater_than_avg[["folio", "ent", "ah04a_2"]]

    return result