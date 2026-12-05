import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_su = tables["ii_su"]

    # Filter households whose "Parcels/Owned Land" is "Yes"
    owned_land_households = df_su[df_su['su021'] == 1.0]['folio'].unique()

    # Filter households whose "Last 5 years HH: disease/accident/hospital HHM?" is "Yes"
    disease_households = df_se[df_se['se01b'] == 1.0]['folio'].unique()

    # Filter households whose "Individual ID" is "01"
    individual_id_01 = df_portad[df_portad['ls'] == '01']

    # Filter households whose "Parcels/Owned Land" is "No" and "Last 5 years HH: disease/accident/hospital HHM?" is "Yes" and "Individual ID" is "01"
    no_owned_land_disease_households = individual_id_01.merge(df_se[df_se['se01b'] == 1.0], on='folio')
    no_owned_land_disease_households = no_owned_land_disease_households.merge(df_su[df_su['su021'] == 3.0], on='folio')

    # Compute average "Age Interviewed" for households whose "Parcels/Owned Land" is "No" and "Last 5 years HH: disease/accident/hospital HHM?" is "Yes" and "Individual ID" is "01"
    avg_age = no_owned_land_disease_households['edad'].mean()

    # Filter households whose "Parcels/Owned Land" is "Yes" and "Last 5 years HH: disease/accident/hospital HHM?" is "Yes" and "Individual ID" is "01" and "Age Interviewed" is at least the average "Age Interviewed"
    result = individual_id_01[individual_id_01['edad'] >= avg_age]
    result = result.merge(df_se[df_se['se01b'] == 1.0], on='folio')
    result = result.merge(df_su[df_su['su021'] == 1.0], on='folio')

    # Return "Household ID", "Age Interviewed", and "State"
    return result[['folio', 'edad', 'ent']]