import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Filter households that own a motor vehicle
    df_motor_vehicle = df_ah[df_ah['ah03d'] == 1]

    # Merge with ii_portad to get the age interviewed
    df_motor_vehicle = pd.merge(df_motor_vehicle, df_portad, on=['folio', 'ls'])

    # Calculate the average age interviewed for households that own a motor vehicle
    avg_age = df_motor_vehicle['edad'].mean()

    # Filter households that own a living house
    df_living_house = df_ah[df_ah['ah03a'] == 1]

    # Merge with ii_portad to get the age interviewed
    df_living_house = pd.merge(df_living_house, df_portad, on=['folio', 'ls'])

    # Filter households with age interviewed greater than the average
    df_living_house = df_living_house[df_living_house['edad'] > avg_age]

    # Get the 10 households with the highest age interviewed
    df_result = df_living_house.nlargest(10, 'edad')[['folio', 'edad']]

    return df_result