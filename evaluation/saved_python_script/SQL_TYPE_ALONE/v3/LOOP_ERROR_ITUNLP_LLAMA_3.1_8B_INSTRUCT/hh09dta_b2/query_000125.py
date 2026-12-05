import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_inr = tables["ii_inr"]
    df_nna = tables["ii_nna"]

    # Filter households whose "HHM owns/shares non-ag business" is "Yes"
    df_nna_yes = df_nna[df_nna["nna01"] == 1]

    # Merge the filtered households with the other tables
    df = pd.merge(df_nna_yes, df_portad, on="folio")
    df = pd.merge(df, df_ah, on=["folio", "ls"])
    df = pd.merge(df, df_inr, on="folio")

    # Calculate total "Value electronic device" (missing values count as 0)
    df["ah04e_2"] = df["ah04e_2"].fillna(0)
    df["total_value_electronic_device"] = df["ah04e_2"].astype(float)

    # Calculate total "Last 12 months quantity sold: dairy products" (missing values count as 0)
    df["inr03a"] = df["inr03a"].fillna(0)
    df["total_last_12_months_quantity_sold_dairy_products"] = df["inr03a"].astype(float)

    # Select the required columns
    df = df[["folio", "edad", "total_value_electronic_device", "total_last_12_months_quantity_sold_dairy_products", "nna02"]]

    return df