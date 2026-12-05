import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_ah = tables["ii_ah"]

    # Filter households whose "State" is "Oaxaca"
    df_portad_oaxaca = df_portad[df_portad['ent'] == 20]

    # Filter households whose "Last 5 years HH: lost viv/neg natural disaster" is "Yes"
    df_se_lost_viv = df_se[df_se['se01d'] == 1]

    # Merge the two dataframes on 'folio'
    df_merged = pd.merge(df_portad_oaxaca, df_se_lost_viv, on='folio')

    # Calculate the average "Age Interviewed" over all households
    avg_age = df_portad['edad'].mean()

    # Filter households whose "Age Interviewed" is greater than the average "Age Interviewed"
    df_merged_age = df_merged[df_merged['edad'] > avg_age]

    # Filter households whose "HHM owns motor vehicle?" is "Yes"
    df_ah_motor_vehicle = df_ah[df_ah['ah03d'] == 1]

    # Merge the two dataframes on 'folio'
    df_final = pd.merge(df_merged_age, df_ah_motor_vehicle, on='folio')

    # Return the total number of households
    return pd.DataFrame({"total_households": [len(df_final)]})