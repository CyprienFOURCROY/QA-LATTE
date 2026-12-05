import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Filter households for which the answer to "HHM owns electronic device?" is "Yes"
    df_ah_filtered = df_ah[(df_ah["ah03e"] == 1) & (~df_ah["ah04e_1"].isna())]

    # Merge the filtered households with the "ii_in" table
    df_merged = pd.merge(df_ah_filtered, df_in, on="folio")

    # Calculate the total "Value electronic device" for each household
    df_merged["total_value_electronic_device"] = df_merged["ah04e_2"].fillna(0)

    # Group the merged table by "State" and calculate the average "Value electronic device" for each group
    df_grouped = df_merged.groupby("ent")["total_value_electronic_device"].mean().reset_index()

    # Sort the grouped table by the average "Value electronic device" in descending order and select the top 10 rows
    df_sorted = df_grouped.sort_values(by="total_value_electronic_device", ascending=False).head(10)

    # Return a DataFrame with the top 10 values of "State" and their corresponding average "Value electronic device"
    return df_sorted