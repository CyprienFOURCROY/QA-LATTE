import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_nna = tables["ii_nna"]

    # Filter households in Oaxaca (state 20) and those who lost their home due to natural disasters
    filtered_portad = df_portad[(df_portad["ent"] == 20) & (df_portad["ls"] == "02")]

    # Merge with SE table to check if they lost their home due to natural disasters
    merged_df = pd.merge(filtered_portad, df_se, on="folio")
    lost_home_households = merged_df[merged_df["se01d"] == 1]

    # Calculate the average age of these households
    avg_age = lost_home_households["edad"].mean()

    # Filter households where age is greater than the average age
    result_df = lost_home_households[lost_home_households["edad"] > avg_age]

    # Merge with NNA table to get information about non-ag business ownership
    final_result = pd.merge(result_df, df_nna, on="folio")

    # Select required columns
    final_result = final_result[["folio", "edad", "ls", "nna01"]]
    
    # Rename columns for clarity
    final_result.columns = ["Household ID", "Age Interviewed", "Lost Home Due to Disaster", "Owns/Shares Non-Ag Business"]
    
    return final_result