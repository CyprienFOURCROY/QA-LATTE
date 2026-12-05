import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Filter households that own bicycles
    df_ah_bicycles = df_ah[df_ah["ah03c"] == 1]

    # Merge with portad table to get household ID and age
    df_ah_bicycles = pd.merge(df_ah_bicycles, df_portad, on="folio")

    # Sort by age in descending order
    df_ah_bicycles = df_ah_bicycles.sort_values(by="edad", ascending=False)

    # Return the required columns
    return df_ah_bicycles[["folio", "edad"]]