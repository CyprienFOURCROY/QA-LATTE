import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households with "Amount received directly Other Government Program" greater than 0
    df_in_filtered = df_in[df_in["in02a10_1"] == 1]

    # Compute average "Age Interviewed" for filtered households
    avg_age = df_in_filtered.merge(df_portad, on="folio")["edad"].mean()

    # Filter households with "State" equal to "Oaxaca" and "Age Interviewed" greater than the average
    df_result = df_portad.merge(df_in, on="folio")[
        (df_portad["ent"] == 20) & (df_portad["edad"] > avg_age)
    ]

    # Select required columns
    df_result = df_result[["folio", "edad", "ent"]]

    return df_result