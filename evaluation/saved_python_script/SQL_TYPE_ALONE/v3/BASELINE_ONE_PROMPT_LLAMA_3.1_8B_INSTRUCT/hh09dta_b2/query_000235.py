import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]
    df_vlh = tables["ii_vlh"]
    df_in = tables["ii_inr"]

    # Filter households that own/shares non-ag business and have total times entered rob house/business/parcel since 2005 greater than 0
    filtered_df = df_in[(df_in["inr02a"] == 1) & (df_in["inr02k"] == 1) & (df_in["vlh18a"] > 0)]

    # Merge the filtered households with the ii_ah table
    merged_df = pd.merge(filtered_df, df_ah, on=["folio", "ls"])

    # Filter the merged dataframe to only include households that have a value for electronic device
    filtered_merged_df = merged_df[~merged_df["ah04e_1"].isnull()]

    # Replace missing values with 0
    filtered_merged_df["ah04e_2"] = filtered_merged_df["ah04e_2"].fillna(0)

    # Calculate the average value of electronic device
    avg_value_electronic_device = filtered_merged_df["ah04e_2"].mean()

    # Return the average value as a one-row DataFrame
    return pd.DataFrame({"average_value_electronic_device": [avg_value_electronic_device]})