import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]

    # Calculate the average age for households where HHM does not own a motor vehicle
    no_motor_vehicle_avg_age = (
        df_portad
        .merge(df_ah, on=["folio", "ls"])
        .query("ah03d == 3")
        ["edad"]
        .mean()
    )

    # Find households that own a motor vehicle, have debt, and age greater than the calculated average
    result = (
        df_portad
        .merge(df_ah, on=["folio", "ls"])
        .merge(df_crh, on=["folio", "ls"])
        .query("ah03d == 1 and crh02_1 == 1 and edad > @no_motor_vehicle_avg_age")
    )

    # Count the number of such households
    count = len(result)

    return pd.DataFrame({"count": [count]})