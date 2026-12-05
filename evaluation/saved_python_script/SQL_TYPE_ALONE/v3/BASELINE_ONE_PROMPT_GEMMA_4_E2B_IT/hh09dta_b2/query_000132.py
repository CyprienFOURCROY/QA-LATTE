import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah_enriched"]

    # 1. Calculate the average "Age Interviewed" for households where "State" (ent) is "Oaxaca" (20)
    oaxaca_df = df_portad[df_portad['ent'] == 20]
    if oaxaca_df.empty:
        # Handle case where no Oaxaca data exists, although unlikely given the dataset context
        avg_age_oaxaca = np.inf
    else:
        avg_age_oaxaca = oaxaca_df['edad'].mean()

    # 2. Identify households where "HHM owns motor vehicle?" (ah03d) is "Yes" (1)
    motor_vehicle_df = df_ah[df_ah['ah03d'] == 1]

    # 3. Join the relevant data
    merged_df = pd.merge(
        df_portad,
        motor_vehicle_df,
        on=['folio', 'ls'],
        how='inner'
    )

    # 4. Filter based on the age condition
    # Age Interviewed (edad) must be less than the calculated average age for Oaxaca
    filtered_df = merged_df[merged_df['edad'] < avg_age_oaxaca]

    # 5. Return all recorded information for the filtered households
    return filtered_df