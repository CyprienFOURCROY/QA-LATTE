import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_su = tables["ii_su"]

    # Filter households with "Parcels/Owned Land" as "Yes"
    df_owned_land = df_su[df_su["su021"] == 1]

    # Filter households with "Last 5 years HH: disease/accident/hospital HHM?" as "Yes"
    df_disease_hospital = df_owned_land[df_owned_land["se01b"] == 1]

    # Filter households with "Individual ID" as "01"
    df_id_01 = df_disease_hospital[df_disease_hospital["ls"] == "01"]

    # Filter households with "Parcels/Owned Land" as "No"
    df_no_owned_land = df_portad[df_portad["ls"] == "01"]

    # Filter households with "Last 5 years HH: disease/accident/hospital HHM?" as "Yes"
    df_disease_hospital_no_owned = df_no_owned_land[df_no_owned_land["ent"] == 20]

    # Compute average "Age Interviewed"
    avg_age = df_disease_hospital_no_owned["edad"].mean()

    # Filter households with "Age Interviewed" at least the average "Age Interviewed"
    df_age_filter = df_id_01[df_id_01["edad"] >= avg_age]

    # Select required columns
    result = df_age_filter[["folio", "edad", "ent"]]

    return result