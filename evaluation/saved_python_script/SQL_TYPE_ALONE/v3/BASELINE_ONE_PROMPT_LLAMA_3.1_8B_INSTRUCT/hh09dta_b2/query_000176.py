import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_portad = tables["ii_portad"]
    
    # Filter households whose "Total debts + interests" is "Value"
    df_filtered = df_crh[df_crh["crh04_1"] == 1]
    
    # Merge with portad table to get state values
    df_merged = pd.merge(df_filtered, df_portad, on="folio")
    
    # Group by state and calculate average total debts + interests
    df_grouped = df_merged.groupby("ent")["crh04_2"].mean().reset_index()
    
    # Filter states with average total debts + interests greater than 0
    df_filtered_avg = df_grouped[df_grouped["crh04_2"] > 0]
    
    # Filter states with at least 5 households
    df_filtered_count = df_merged.groupby("ent")["folio"].count().reset_index()
    df_filtered_count = df_filtered_count[df_filtered_count["folio"] >= 5]
    df_filtered_count = df_filtered_count.rename(columns={"folio": "count"})
    df_filtered_avg = pd.merge(df_filtered_avg, df_filtered_count, on="ent")
    
    # Filter states with highest average total debts + interests
    df_filtered_max = df_filtered_avg.nlargest(10, "crh04_2")
    
    # Calculate average total debts + interests for each state
    df_result = df_filtered_max[["ent", "crh04_2"]].groupby("ent").mean().reset_index()
    
    # Rename columns
    df_result = df_result.rename(columns={"crh04_2": "average_total_debts"})
    
    return df_result