import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]
    df_nna = tables["ii_nna"]

    # Filter households whose "HHM owns/shares non-ag business" is "Yes"
    df_filtered = df_nna[df_nna["nna01"] == 1]

    # Merge the filtered households with the other tables
    df_merged = pd.merge(df_filtered, df_portad, on="folio")
    df_merged = pd.merge(df_merged, df_ah, on=["folio", "ls"])
    df_merged = pd.merge(df_merged, df_in, on="folio")

    # Calculate total "Value electronic device" (missing values count as 0)
    df_merged["ah04e_2"] = df_merged["ah04e_2"].fillna(0)
    total_value_electronic_device = df_merged["ah04e_2"].sum()

    # Calculate total "Last 12 months quantity sold: dairy products" (missing values count as 0)
    df_merged["inr03a"] = df_merged["inr03a"].fillna(0)
    total_last_12_months_quantity_sold_dairy_products = df_merged["inr03a"].sum()

    # Select the required columns
    df_result = df_merged[["folio", "edad", total_value_electronic_device, total_last_12_months_quantity_sold_dairy_products, "nna02"]]

    # Rename the columns
    df_result.columns = ["Household ID", "Age Interviewed", "Total Value Electronic Device", "Total Last 12 Months Quantity Sold: Dairy Products", "Last 12 Months Number Non-Ag Business Owned/Shared"]

    return df_result