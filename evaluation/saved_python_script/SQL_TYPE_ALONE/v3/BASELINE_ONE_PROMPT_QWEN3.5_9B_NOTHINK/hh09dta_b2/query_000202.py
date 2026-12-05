import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]

    # Merge tables on folio
    df_merged = df_portad.merge(df_ah, on="folio", how="inner")
    df_merged = df_merged.merge(df_nna, on="folio", how="inner")

    # Filter households where "HHM owns/shares non-ag business" (nna01) is "Yes" (1)
    # Ignore missing values (NaN)
    mask_nna_yes = df_merged["nna01"] == 1.0
    df_filtered = df_merged[mask_nna_yes]

    # Calculate average "Value electronic device" (ah04e_2) for these households
    # Ignore missing values
    avg_value = df_filtered["ah04e_2"].mean()

    # Filter the original merged dataframe (or filtered one) for households where
    # "Value electronic device" (ah04e_2) is greater than the calculated average
    # Ignore missing values in the comparison
    mask_greater = df_merged["ah04e_2"] > avg_value

    # Select required columns: Household ID (folio) and Value electronic device (ah04e_2)
    result = df_merged[mask_greater][["folio", "ah04e_2"]]

    return result