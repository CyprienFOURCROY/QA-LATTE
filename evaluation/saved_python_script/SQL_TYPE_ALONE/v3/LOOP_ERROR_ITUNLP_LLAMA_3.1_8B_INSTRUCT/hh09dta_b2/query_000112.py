import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households with "Amount received directly Other Government Program" greater than 0
    df_in_filtered = df_in[df_in["in02a10_1"] == 1]

    # Compute average "Age Interviewed" for filtered households
    avg_age = df_in_filtered["ent"].mean()

    # Filter households with "State" equal to "Oaxaca" and "Age Interviewed" greater than the average
    df_portad_filtered = df_portad[(df_portad["ent"] == 20) & (df_portad["edad"] > avg_age)]

    # Select required columns
    result = df_portad_filtered[["folio", "edad", "ent"]]

    return result