import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_ah = tables["ii_ah"]

    # Filter households whose "Borrowed helped HH events" is "Borrowed" and 
    # for which the answer to "Value electronic device?" is "Yes"
    filtered_df = df_se.merge(df_ah, on=["folio", "ls"])
    filtered_df = filtered_df[(filtered_df["se05_1a"] == 1) & 
                              (filtered_df["ah04e_1"] == 1)]

    # Group by "State" and calculate the average "Value electronic device"
    avg_electronic_device = filtered_df.groupby("ent")["ah04e_2"].mean().reset_index()

    # Filter households whose average "Value electronic device" is greater than 
    # the average, across values of "State" occurring among these households, 
    # of the average "Value electronic device" among their households
    avg_electronic_device["avg_electronic_device"] = avg_electronic_device["ah04e_2"]
    avg_electronic_device = avg_electronic_device.merge(avg_electronic_device.groupby("ent")["avg_electronic_device"].mean().reset_index(), on="ent")
    avg_electronic_device = avg_electronic_device[avg_electronic_device["ah04e_2"] > avg_electronic_device["avg_electronic_device"]]

    # Sort the result by average "Value electronic device" in descending order
    avg_electronic_device = avg_electronic_device.sort_values(by="ah04e_2", ascending=False)

    return avg_electronic_device