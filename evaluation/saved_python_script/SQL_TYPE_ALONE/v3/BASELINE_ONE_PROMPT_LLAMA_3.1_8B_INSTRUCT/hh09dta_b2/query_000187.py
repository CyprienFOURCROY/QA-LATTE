import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_nna = tables["ii_nna"]

    # Filter households whose "Individual ID" is "01"
    df_in_filtered = df_in[df_in["ls"] == "01"]

    # Filter households whose "HHM owns/shares non-ag business" is "Yes"
    df_nna_filtered = df_nna[df_nna["nna01"] == 1]

    # Merge the two filtered DataFrames on "folio"
    df_merged = pd.merge(df_in_filtered, df_nna_filtered, on="folio")

    # Filter households whose "State" is "Oaxaca"
    df_portad_filtered = df_portad[df_portad["ent"] == 20]

    # Filter households whose "Individual ID" is "01"
    df_portad_filtered = df_portad_filtered[df_portad_filtered["ls"] == "01"]

    # Merge the two filtered DataFrames on "folio"
    df_merged_portad = pd.merge(df_merged, df_portad_filtered, on="folio")

    # Compute the average "Age Interviewed" over all households whose "Individual ID" is "01" and whose "State" is "Oaxaca"
    avg_age = df_portad_filtered["edad"].mean()

    # Filter households whose "Age Interviewed" is greater than the average "Age Interviewed"
    df_result = df_merged_portad[df_merged_portad["edad"] > avg_age]

    return df_result