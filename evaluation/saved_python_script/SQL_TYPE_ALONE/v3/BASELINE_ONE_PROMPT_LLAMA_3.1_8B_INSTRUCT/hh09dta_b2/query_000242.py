import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]

    # Filter households whose "Individual ID" is "01" and whose "HHM owns/shares non-ag business" is "Yes"
    filtered_nna = df_nna[(df_nna["nna01"] == 1) & (df_nna["nna02"] > 0)]

    # Filter households whose "Individual ID" is "01"
    filtered_portad = df_portad[df_portad["ls"] == "01"]

    # Compute the average "Age Interviewed" over the filtered households
    avg_age = filtered_portad["edad"].mean()

    # Filter households whose "Age Interviewed" is greater than the average "Age Interviewed"
    filtered_portad = filtered_portad[filtered_portad["edad"] > avg_age]

    # Merge the filtered households with the filtered households from ii_nna
    merged = pd.merge(filtered_portad, filtered_nna, on="folio")

    # Select the required columns
    result = merged[["folio", "ent"]]

    return result