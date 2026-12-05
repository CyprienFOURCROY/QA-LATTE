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

    # Filter the merged table for which the answer to "State" is among the 5 values with the highest average "Value electronic device"
    df_grouped = df_merged.groupby("ent")["ah04e_2"].mean().reset_index()
    df_grouped = df_grouped.sort_values(by="ah04e_2", ascending=False).head(5)
    df_filtered = df_merged[df_merged["ent"].isin(df_grouped["ent"])]

    # Calculate the average "Value electronic device" for each "State"
    df_avg = df_filtered.groupby("ent")["ah04e_2"].mean().reset_index()

    # Return the average "Value electronic device" for each "State"
    return df_avg