import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Extract the required tables
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_ah = tables["ii_ah"]

    # Filter the households for which the answer to "HHM owns motor vehicle?" is "Yes"
    df_motor_vehicle_yes = df_ah[df_ah["ah03d"] == 1]

    # Filter the households for which the answer to "HHM owns motor vehicle?" is "No"
    df_motor_vehicle_no = df_ah[df_ah["ah03d"] == 3]

    # Compute the average "Age Interviewed" for households for which the answer to "HHM owns motor vehicle?" is "No"
    avg_age_motor_vehicle_no = df_motor_vehicle_no["edad"].mean()

    # Filter the households for which the answer to "Last 12 months money owed credit/loans" is "Value"
    df_credit_value = df_crh[df_crh["crh02_1"] == 1]

    # Filter the households for which the answer to "HHM owns motor vehicle?" is "Yes" and whose "Last 12 months money owed credit/loans" is "Value" and whose "Age Interviewed" is greater than the average "Age Interviewed" for households for which the answer to "HHM owns motor vehicle?" is "No"
    df_result = df_motor_vehicle_yes[(df_motor_vehicle_yes["edad"] > avg_age_motor_vehicle_no) & (df_motor_vehicle_yes["folio"].isin(df_credit_value["folio"].tolist()))]

    # Return the total number of households in the result
    return pd.DataFrame({"total_households": [len(df_result)]})