import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_inr = tables["ii_inr"]

    # Filter households where "Last 12 months HHM produce/sell dairy food" is "Yes"
    dairy_producers = df_inr[df_inr["inr02a"] == 1.0]

    # Merge with ii_ah to get household assets
    merged = pd.merge(dairy_producers, df_ah, on=["folio", "ls"], how="inner")

    # Calculate total "Value electronic device" (ah04e_2) with missing values as 0
    merged["electronic_device_value"] = merged["ah04e_2"].fillna(0)

    # Group by household (folio) and sum the electronic device values
    household_totals = merged.groupby("folio")["electronic_device_value"].sum().reset_index()

    # Calculate the average across households
    avg_value = household_totals["electronic_device_value"].mean()

    return pd.DataFrame({"average_electronic_device_value": [avg_value]})