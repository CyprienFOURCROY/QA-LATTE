import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_se = tables["ii_se"]
    df_nna = tables["ii_nna"]

    # Filter households whose "HHM owns/shares non-ag business" is "Yes"
    df_nna_yes = df_nna[df_nna["nna01"] == 1.0]

    # Merge df_portad with df_nna_yes on "folio"
    df_portad_nna = pd.merge(df_portad, df_nna_yes[["folio"]], on="folio")

    # Compute average "Age Interviewed" over all households whose "HHM owns/shares non-ag business" is "Yes"
    avg_age = df_portad_nna["edad"].mean()

    # Filter households whose "Last 5 years HH: unemployment/failure com HHM" is "Yes"
    df_se_yes = df_se[df_se["se01c"] == 1.0]

    # Merge df_portad with df_se_yes on "folio"
    df_portad_se = pd.merge(df_portad, df_se_yes[["folio"]], on="folio")

    # Filter households whose "Age Interviewed" is greater than the average "Age Interviewed"
    df_result = df_portad_se[df_portad_se["edad"] > avg_age]

    # Select required columns
    df_result = df_result[["folio", "edad", "ent", "ls"]]

    return df_result