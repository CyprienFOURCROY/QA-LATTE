import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Filter households whose "Last 12 months HHM produce/sell dairy food" is "Yes"
    df_filtered = df_in[df_in["inr02a"] == 1]

    # Merge the filtered households with the ii_ah table
    df_merged = pd.merge(df_filtered, df_ah, on="folio")

    # Replace missing values with 0
    df_merged["ah04e_2"] = df_merged["ah04e_2"].fillna(0)

    # Calculate the average "Value electronic device"
    avg_value_electronic_device = df_merged["ah04e_2"].mean()

    return pd.DataFrame({"average_value_electronic_device": [avg_value_electronic_device]})