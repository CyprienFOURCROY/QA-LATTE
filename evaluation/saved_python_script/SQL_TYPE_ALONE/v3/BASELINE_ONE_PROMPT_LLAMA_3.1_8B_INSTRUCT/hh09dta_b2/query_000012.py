import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]

    # Filter households whose "State" is "Oaxaca" and whose "HHM owns/shares non-ag business" is "Yes"
    df_filtered = df_portad[(df_portad["ent"] == 20) & (df_nna["nna01"] == 1)]

    # Compute the average "Age Interviewed" over all households whose "State" is "Oaxaca" and whose "HHM owns/shares non-ag business" is "No"
    df_portad_no_business = df_portad[(df_portad["ent"] == 20) & (df_nna["nna01"] == 2)]
    avg_age_no_business = df_portad_no_business["edad"].mean()

    # Filter households whose "Age Interviewed" is greater than the average "Age Interviewed" computed above
    df_filtered = df_filtered[df_filtered["edad"] > avg_age_no_business]

    # Select the required columns
    df_filtered = df_filtered[["folio", "edad", "nna01"]]

    return df_filtered