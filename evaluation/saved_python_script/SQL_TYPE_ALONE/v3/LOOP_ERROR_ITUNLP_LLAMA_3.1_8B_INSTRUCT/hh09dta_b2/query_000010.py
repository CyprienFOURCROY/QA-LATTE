import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_in = tables["ii_inr"]
    df_ah = tables["ii_ah"]

    # Filter households whose "Last 12 months HHM produce/sell dairy food" is "Yes"
    df_dairy = df_in[df_in["inr02a"] == 1]

    # Merge the filtered households with the ii_ah table
    df_dairy_ah = pd.merge(df_dairy, df_ah, on="folio")

    # Replace missing values in "ah04e_1" with 0
    df_dairy_ah["ah04e_1"] = df_dairy_ah["ah04e_1"].fillna(0)

    # Calculate the average of "ah04e_2" (Value electronic device) across households
    avg_electronic_device = df_dairy_ah["ah04e_2"].mean()

    # Return the average as a one-row DataFrame
    return pd.DataFrame({"average_electronic_device": [avg_electronic_device]})