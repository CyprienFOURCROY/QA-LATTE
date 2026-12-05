import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]

    # Compute average age for households whose "HHM owns/shares non-ag business" is "No"
    avg_age_no_business = df_nna[df_nna["nna01"] == 2]["nna01"].mean()

    # Filter households whose "HHM owns/shares non-ag business" is "Yes" and "Age Interviewed" is greater than the average age
    filtered_df = df_portad[(df_portad["rel"] == 1) & (df_portad["edad"] > avg_age_no_business)]

    # Select required columns
    result_df = filtered_df[["folio", "edad", "rel"]]

    return result_df