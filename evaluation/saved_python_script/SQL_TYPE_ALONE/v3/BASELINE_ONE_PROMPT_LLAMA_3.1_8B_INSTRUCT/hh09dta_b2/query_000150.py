import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]
    df_su = tables["ii_su"]
    df_nna = tables["ii_nna"]

    # Filter households for which the answer to "Feel safe at home?" is "Unsafe" or "Very unsafe"
    # and whose "HHM owns/shares non-ag business" is "Yes" and whose "How much money has the household paid in the last 12 months" is "Value"
    filtered_df = df_vlh[(df_vlh["vlh04"] == 3) | (df_vlh["vlh04"] == 4)]  # Feel safe at home? Unsafe or Very unsafe
    filtered_df = filtered_df[(df_nna["nna01"] == 1)]  # HHM owns/shares non-ag business Yes
    filtered_df = filtered_df[(df_crh["crh03_1"] == 1)]  # How much money has the household paid in the last 12 months Value

    # Merge the filtered households with the other tables
    merged_df = pd.merge(filtered_df, df_portad, on="folio")
    merged_df = pd.merge(merged_df, df_crh, on="folio")
    merged_df = pd.merge(merged_df, df_vlh, on="folio")
    merged_df = pd.merge(merged_df, df_su, on="folio")
    merged_df = pd.merge(merged_df, df_nna, on="folio")

    # Calculate the average of "Value money paid in pesos last 12 months" for each "State"
    average_df = merged_df.groupby("ent")["crh03_2"].mean().reset_index()

    # Get the top 5 values of "State" with the highest average
    top_5_df = average_df.nlargest(5, "crh03_2")

    return top_5_df