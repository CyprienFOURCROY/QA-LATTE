import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Load the relevant tables
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]
    df_inr = tables["ii_inr"]
    
    # Merge the tables based on the common columns
    merged_df = pd.merge(df_portad, df_ah, on=["folio", "ls"])
    merged_df = pd.merge(merged_df, df_nna, on="folio")
    merged_df = pd.merge(merged_df, df_inr, on=["folio", "ls"])
    
    # Filter the households where HHM owns/shares non-ag business and produces/sells dairy food
    filtered_df = merged_df[(merged_df["nna01"] == 1) & (merged_df["inr02a"] == 1)]
    
    # Calculate the average age interviewed for all these households
    avg_age_all = filtered_df["edad"].mean()
    
    # Group by state and calculate the average age interviewed for each state
    grouped_df = filtered_df.groupby("ent")["edad"].mean().reset_index()
    
    # Filter states where the average age is greater than the overall average
    filtered_grouped_df = grouped_df[grouped_df["edad"] > avg_age_all]
    
    # Sort by average age in descending order and get the top 10 states
    result_df = filtered_grouped_df.sort_values(by="edad", ascending=False).head(10)
    
    # Rename columns for clarity
    result_df.columns = ["state", "average_age"]
    
    return result_df