import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Filter households that received Liconsa Milk
    milk_received = df_in[df_in["in03a"] == 1]

    # Merge with households table to get total Value electronic device
    merged = pd.merge(milk_received, df_ah, on="folio")

    # Replace missing values with 0
    merged["ah04e_2"] = merged["ah04e_2"].fillna(0)

    # Calculate total Value electronic device
    merged["total_value_electronic_device"] = merged["ah04e_2"].astype(float)

    # Sort by total Value electronic device in descending order
    sorted_merged = merged.sort_values(by="total_value_electronic_device", ascending=False)

    # Get top 10 households
    top_10 = sorted_merged.head(10)

    return top_10