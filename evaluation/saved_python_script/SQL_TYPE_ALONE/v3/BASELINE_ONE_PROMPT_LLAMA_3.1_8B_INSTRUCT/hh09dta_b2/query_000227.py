import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households that own a living house and have a value for living house
    df_house = df_in[(df_in["ah03a"] == 1) & (df_in["ah04a_1"] != 8)]

    # Filter households that own a motor car and have a value for motor car
    df_motor_car = df_house[df_house["ah03d1"] == 1]

    # Compute the average value of living house for households that own a motor car
    avg_value = df_motor_car["ah04d1_2"].mean()

    # Filter households that own a living house and have a value for living house greater than the average
    df_high_value = df_house[df_house["ah04d1_2"] > avg_value]

    # Filter households that own a living house and have the highest age interviewed
    df_max_age = df_high_value.loc[df_high_value["edad"].idxmax()]

    # Return a DataFrame with the household ID and age interviewed
    return pd.DataFrame(
        {"Household ID": [df_max_age["folio"]], "Age Interviewed": [df_max_age["edad"]]}
    )