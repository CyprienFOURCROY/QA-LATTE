import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]

    # Filter households whose "State" is "Oaxaca"
    df_oaxaca = df_portad[df_portad["ent"] == 20]

    # Filter households whose "Amount received directly Other Government Program" is greater than 0
    df_oaxaca_program = df_oaxaca[df_oaxaca["in02a10_1"] == 1]

    # Filter households whose "Which type of institution HHM have savings: Bank" is "Bank"
    df_oaxaca_bank = df_oaxaca_program[df_oaxaca_program["crh01_1b"] == 2]

    # Filter households whose "Last 12 months money owed credit/loans" is "Value"
    df_oaxaca_value = df_oaxaca_bank[df_oaxaca_bank["crh02_1"] == 1]

    # Compute the average "Age Interviewed"
    avg_age = df_oaxaca_value["edad"].mean()

    return pd.DataFrame({"average_age": [avg_age]})