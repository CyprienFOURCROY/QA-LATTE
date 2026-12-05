import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    
    # Filter households where HHM owns electronic devices
    households_with_electronic_devices = df_ah[df_ah["ah04e_1"] == 1]
    
    # Merge with portad to get age information
    merged_df = pd.merge(households_with_electronic_devices, df_portad, on=["folio", "ls"])
    
    # Group by state and calculate average age and count
    result = merged_df.groupby("ent").agg({"edad": ["mean", "count"]}).reset_index()
    
    # Rename columns for clarity
    result.columns = ["state", "average_age", "household_count"]
    
    # Filter states with at least 50 households
    result = result[result["household_count"] >= 50]
    
    # Sort by average age in descending order
    result = result.sort_values(by="average_age", ascending=False)
    
    # Get top 10 states
    result = result.head(10)
    
    return result