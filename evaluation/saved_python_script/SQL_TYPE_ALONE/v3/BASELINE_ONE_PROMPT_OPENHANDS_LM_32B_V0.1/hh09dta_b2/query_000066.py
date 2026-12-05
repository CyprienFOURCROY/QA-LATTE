import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    
    # Filter households that own a motor vehicle
    households_with_motor_vehicle = df_ah[df_ah["ah03d"] == 1]
    
    # Merge with portad to get age information
    merged_df = pd.merge(households_with_motor_vehicle, df_portad, on=["folio", "ls"])
    
    # Group by state and calculate average age and count
    result = merged_df.groupby("ent").agg({"edad": ["mean", "count"]})
    
    # Rename columns for clarity
    result.columns = ["average_age", "count"]
    
    # Filter states with at least 5 households
    result = result[result["count"] >= 5]
    
    # Sort by average age in descending order
    result = result.sort_values(by="average_age", ascending=False)
    
    # Get the top 5 states
    result = result.head(5)
    
    # Reset index to make ent a column
    result = result.reset_index()
    
    return result