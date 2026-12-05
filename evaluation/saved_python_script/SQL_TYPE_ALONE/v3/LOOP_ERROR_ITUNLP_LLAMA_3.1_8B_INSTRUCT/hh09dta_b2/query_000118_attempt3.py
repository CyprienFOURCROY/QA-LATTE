import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_ah = tables["ii_ah"]

    # Filter households whose "State" is "Oaxaca" and for which the answer to "Feel safe at home?" is "Unsafe" or "Very unsafe" and for which the answer to "HHM owns living house?" is "Yes"
    filtered_df = df_portad[(df_portad["ent"] == 20) & (df_vlh["vlh04"] == 3) & (df_ah["ah03a"] == 1)]

    # Merge the filtered DataFrame with the "ii_vlh" and "ii_ah" tables
    merged_df = pd.merge(filtered_df, df_vlh, on="folio")
    merged_df = pd.merge(merged_df, df_ah, on="folio")

    # Compute the average "Value living house" (ignoring missing values)
    avg_value = merged_df["ah04a_2"].dropna().mean()

    # Filter the merged DataFrame to include only households whose "Value living house" is greater than the average
    result_df = merged_df[merged_df["ah04a_2"].notna()][merged_df["ah04a_2"] > avg_value]

    # Select the required columns
    result_df = result_df[["folio", "ls", "ah04a_2"]]

    return result_df