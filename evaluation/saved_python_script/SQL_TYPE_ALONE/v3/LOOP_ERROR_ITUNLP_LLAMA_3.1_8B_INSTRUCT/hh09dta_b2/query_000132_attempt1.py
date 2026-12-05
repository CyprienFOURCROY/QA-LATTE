import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Filter households where "HHM owns motor vehicle?" is "Yes"
    df_motor_vehicle = df_ah[df_ah["ah03d"] == 1]

    # Filter households where "State" is "Oaxaca"
    df_oaxaca = df_portad[df_portad["ent"] == 20]

    # Compute average "Age Interviewed" for households in Oaxaca
    avg_age_oaxaca = df_oaxaca["edad"].mean()

    # Filter households where "Age Interviewed" is less than the average "Age Interviewed" in Oaxaca
    df_younger_than_avg_age = df_motor_vehicle[df_motor_vehicle["edad"] < avg_age_oaxaca]

    # Return all recorded information for these households
    return df_younger_than_avg_age