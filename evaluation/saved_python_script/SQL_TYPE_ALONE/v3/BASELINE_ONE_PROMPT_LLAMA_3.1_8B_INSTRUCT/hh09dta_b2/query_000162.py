import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_ah = tables["ii_ah"]

    # Filter households for which the answer to "HHM owns motor car?" is "No"
    df_no_motor_car = df_ah[(df_ah["ah03d1"] == 3) & (df_ah["ah04d1_1"] > 0)]

    # Filter households for which the answer to "HHM owns motor car?" is "Yes" and whose "Value living house" is greater than 0
    df_yes_motor_car = df_ah[(df_ah["ah03d1"] == 1) & (df_ah["ah04d1_1"] > 0)]

    # Compute the average "Value living house" for households that own a motor car
    avg_value_living_house = df_yes_motor_car["ah04d1_1"].mean()

    # Filter households for which the answer to "HHM owns motor car?" is "No" and whose "Value living house" is greater than the average
    df_final = df_no_motor_car[df_no_motor_car["ah04d1_1"] > avg_value_living_house]

    # Select the required columns
    df_final = df_final[["folio", "ah03d1", "ah04d1_1"]]

    return df_final