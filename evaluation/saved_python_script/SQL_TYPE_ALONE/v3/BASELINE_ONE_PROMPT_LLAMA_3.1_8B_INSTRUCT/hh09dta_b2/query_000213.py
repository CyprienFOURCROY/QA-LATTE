import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households for which the answer to "HHM owns motor car?" is "Yes"
    df_motor_car = df_portad[df_portad["ah03d1"] == 1]

    # Filter households for which the answer to "Amount received directly Other Government Program" is greater than 0
    df_other_gov_program = df_in[df_in["in02a10_1"] == 1]

    # Merge the two filtered DataFrames
    df_merge = pd.merge(df_motor_car, df_other_gov_program, on="folio")

    # Filter households for which the answer to "Amount received directly Other Government Program" is greater than 0
    df_merge = df_merge[df_merge["in02a10_2"] > 0]

    # Compute the average "Age Interviewed"
    avg_age = df_merge["edad"].mean()

    return pd.DataFrame({"average_age": [avg_age]})