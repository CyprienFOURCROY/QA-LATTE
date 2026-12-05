import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Filter households from Oaxaca
    oaxaca_households = df_portad[df_portad['ent'] == 20]

    # Compute average age interviewed for Oaxaca households
    avg_age_oaxaca = oaxaca_households['edad'].mean()

    # Filter households where HHM owns motor vehicle and age interviewed is less than average age
    households_with_motor_vehicle = df_ah[df_ah['ah03d'] == 1]
    households_with_motor_vehicle_and_age = df_portad[(df_portad['edad'] < avg_age_oaxaca) & (df_portad['folio'].isin(households_with_motor_vehicle['folio']))]

    # Merge all tables on folio
    df_nna = tables["ii_nna"]
    df_vlh = tables["ii_vlh"]

    merged_df = pd.merge(households_with_motor_vehicle_and_age, df_ah, on='folio')
    merged_df = pd.merge(merged_df, df_nna, on='folio')
    merged_df = pd.merge(merged_df, df_vlh, on='folio')

    return merged_df