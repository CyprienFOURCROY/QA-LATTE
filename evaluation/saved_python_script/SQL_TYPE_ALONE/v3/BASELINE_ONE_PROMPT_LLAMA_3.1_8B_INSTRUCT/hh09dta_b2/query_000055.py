import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Filter households that received Liconsa Milk
    df_liconsa = df_in[df_in["in03a"] == 1]

    # Merge with households that have electronic device information
    df_electronic_device = df_ah.merge(df_portad, on="folio")

    # Calculate total value of electronic devices, ignoring missing values
    df_electronic_device["total_value_electronic_device"] = (
        df_electronic_device["ah04e_1"].replace({8: 0}).astype(float) +
        df_electronic_device["ah04e_2"].replace({8: 0}).astype(float)
    )

    # Merge with Liconsa households
    df_liconsa_electronic_device = df_liconsa.merge(df_electronic_device, on="folio")

    # Filter households with highest total value of electronic devices
    df_top_households = df_liconsa_electronic_device.nlargest(10, "total_value_electronic_device")

    return df_top_households