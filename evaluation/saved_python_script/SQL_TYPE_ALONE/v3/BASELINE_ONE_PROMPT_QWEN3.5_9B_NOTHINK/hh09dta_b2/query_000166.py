import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    
    # Filter for "HHM decide money selling: dairy food" == "The respondent"
    # Mapping: 1 -> The respondent
    mask_dairy = df_inr["inr05a_1"] == 1.0
    
    # Filter for "Do you know family/friend who has been robbed house/business in the last 5 years?" == "Yes"
    # Mapping: 1 -> Yes
    mask_robbed = df_inr["vlh08a"] == 1.0
    
    # Combine masks
    mask_combined = mask_dairy & mask_robbed
    
    # Apply mask to portad to get relevant households
    df_filtered = df_portad[mask_combined]
    
    # Group by State (ent) and calculate average age and count
    # ent column contains the state code
    result = df_filtered.groupby("ent").agg(
        avg_age=("edad", "mean"),
        count=("edad", "count")
    ).reset_index()
    
    # Filter for groups with at least 2 households
    result = result[result["count"] >= 2]
    
    # Sort by average age descending
    result = result.sort_values("avg_age", ascending=False)
    
    # Select top 5
    result = result.head(5)
    
    # Rename columns to match expected output format if necessary, 
    # but the prompt asks for "Which 5 values of State... and that average, and the number"
    # We will return ent, avg_age, count
    result = result[["ent", "avg_age", "count"]]
    
    return result