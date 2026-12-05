import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]

    # Filter households whose "State" is "Oaxaca" and whose "HHM owns/shares non-ag business" is "Yes"
    df_portad_oaxaca_yes = df_portad[(df_portad["ent"] == 20) & (df_nna["folio"].isin(df_portad["folio"])) & (df_nna["nna01"] == 1)]

    # Filter households whose "State" is "Oaxaca" and whose "HHM owns/shares non-ag business" is "No"
    df_portad_oaxaca_no = df_portad[(df_portad["ent"] == 20) & (df_nna["folio"].isin(df_portad["folio"])) & (df_nna["nna01"] == 2)]

    # Compute the average "Age Interviewed" over all households whose "State" is "Oaxaca" and whose "HHM owns/shares non-ag business" is "No"
    avg_age_oaxaca_no = df_portad_oaxaca_no["edad"].mean()

    # Filter households whose "Age Interviewed" is greater than the average "Age Interviewed"
    df_portad_oaxaca_yes_greater_avg_age = df_portad_oaxaca_yes[df_portad_oaxaca_yes["edad"] > avg_age_oaxaca_no]

    # Select the required columns
    result = df_portad_oaxaca_yes_greater_avg_age[["folio", "edad", "nna01"]]

    return result