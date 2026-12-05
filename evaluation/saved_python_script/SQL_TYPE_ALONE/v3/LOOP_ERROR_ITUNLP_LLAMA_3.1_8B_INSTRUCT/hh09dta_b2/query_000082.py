import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]

    # Filter households whose "HHM owns/shares non-ag business" is "No"
    no_business = df_nna[df_nna["nna01"] == 2]

    # Compute average "Age Interviewed" for these households
    avg_age = no_business["nna01"].map(lambda x: df_portad.loc[df_portad["folio"] == df_nna.loc[df_nna["folio"] == df_nna["folio"], "folio"].iloc[0], "edad"].iloc[0] if x == 2 else np.nan).mean()

    # Filter households whose "HHM owns/shares non-ag business" is "Yes" and whose "Age Interviewed" is greater than the average
    yes_business = df_nna[df_nna["nna01"] == 1]
    yes_business = yes_business[yes_business["nna01"].map(lambda x: df_portad.loc[df_portad["folio"] == df_nna.loc[df_nna["folio"] == df_nna["folio"], "folio"].iloc[0], "edad"].iloc[0] if x == 1 else np.nan) > avg_age]

    # Select required columns
    result = yes_business[["folio", "nna01", "nna02"]]

    return result