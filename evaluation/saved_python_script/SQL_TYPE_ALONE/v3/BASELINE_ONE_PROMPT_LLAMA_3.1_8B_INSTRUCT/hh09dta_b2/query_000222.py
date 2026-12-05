import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_se = tables["ii_se"]

    # Compute average age for households with non-ag business
    avg_age = df_nna[df_nna["nna01"] == 1]["edad"].mean()

    # Filter households with unemployment/failure and age greater than average
    filtered_df = df_portad[
        (df_portad["ent"] == 20) &  # State is Oaxaca
        (df_portad["rel"] == 20) &  # Result Interview is 20
        (df_se["se01c"] == 1) &  # Unemployment/failure is Yes
        (df_portad["edad"] > avg_age)  # Age is greater than average
    ]

    # Select required columns
    result_df = filtered_df[["folio", "edad", "ent", "ls"]]

    return result_df