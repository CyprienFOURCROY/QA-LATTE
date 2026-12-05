import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]

    # Filter households where HHM owns motor vehicle is "Yes"
    df_ah_yes_motor_vehicle = df_ah[df_ah['ah03d'] == 1.0]

    # Filter households where HHM owns motor vehicle is "No"
    df_ah_no_motor_vehicle = df_ah[df_ah['ah03d'] == 3.0]

    # Merge df_portad with df_ah_no_motor_vehicle on 'folio'
    df_portad_no_motor_vehicle = pd.merge(df_portad, df_ah_no_motor_vehicle[['folio']], on='folio')

    # Calculate average "Age Interviewed" for households where HHM owns motor vehicle is "No"
    avg_age_no_motor_vehicle = df_portad_no_motor_vehicle['edad'].mean()

    # Filter households where "Age Interviewed" is greater than the average "Age Interviewed" for households where HHM owns motor vehicle is "No"
    df_portad_greater_avg_age = df_portad[df_portad['edad'] > avg_age_no_motor_vehicle]

    # Merge df_ah_yes_motor_vehicle with df_crh on 'folio'
    df_ah_crh = pd.merge(df_ah_yes_motor_vehicle, df_crh, on='folio')

    # Filter households where "Last 12 months money owed credit/loans" is "Value"
    df_ah_crh_value = df_ah_crh[df_ah_crh['crh02_1'] == 1.0]

    # Merge df_portad_greater_avg_age with df_ah_crh_value on 'folio'
    df_result = pd.merge(df_portad_greater_avg_age, df_ah_crh_value[['folio']], on='folio')

    # Count the number of households
    count = len(df_result)

    return pd.DataFrame({"count": [count]})