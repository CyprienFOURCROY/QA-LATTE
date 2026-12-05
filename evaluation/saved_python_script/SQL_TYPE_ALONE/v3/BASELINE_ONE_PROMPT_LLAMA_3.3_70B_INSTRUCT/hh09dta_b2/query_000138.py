import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]

    # Filter households whose "State" is "Oaxaca"
    df_portad_oaxaca = df_portad[df_portad['ent'] == 20]

    # Merge with ii_ah to filter households whose "HHM owns motor vehicle?" is "Yes"
    df_oaxaca_ah = pd.merge(df_portad_oaxaca, df_ah, on=['folio', 'ls'])
    df_oaxaca_ah_yes_motor_vehicle = df_oaxaca_ah[df_oaxaca_ah['ah03d'] == 1]

    # Merge with ii_crh to filter households whose "How much money has the household paid in the last 12 months" is "Value"
    df_oaxaca_ah_crh = pd.merge(df_oaxaca_ah_yes_motor_vehicle, df_crh, on='folio')
    df_oaxaca_ah_crh_value_paid = df_oaxaca_ah_crh[df_oaxaca_ah_crh['crh03_1'] == 1]

    # Calculate the average of "Value money paid in pesos last 12 months" (ignoring missing values)
    average_value_paid = df_oaxaca_ah_crh_value_paid['crh03_2'].mean(skipna=True)

    return pd.DataFrame({"average_value_paid": [average_value_paid]})