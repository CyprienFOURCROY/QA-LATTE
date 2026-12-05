import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_nna = tables["ii_nna"]

    # Calculate the average age interviewed
    avg_age = df_portad["edad"].mean()

    # Merge the tables based on folio
    merged_df = pd.merge(df_portad, df_vlh, on="folio")
    merged_df = pd.merge(merged_df, df_nna, on="folio")

    # Filter the households that meet the conditions
    filtered_df = merged_df[
        (merged_df["nna01"] == 1) & 
        (merged_df["vlh18a"] > 0) & 
        (merged_df["edad"] > avg_age)
    ]

    # Sort by age in descending order and get the top 9 households
    result_df = filtered_df.sort_values(by="edad", ascending=False).head(9)

    # Select the required columns
    result_df = result_df[["folio", "edad", "nna01", "vlh18a"]]
    
    # Rename columns for clarity
    result_df.columns = ["Household ID", "Age Interviewed", "HHM owns/shares non-ag business", "Total times entered rob house/business/parcel since 2005"]

    return result_df