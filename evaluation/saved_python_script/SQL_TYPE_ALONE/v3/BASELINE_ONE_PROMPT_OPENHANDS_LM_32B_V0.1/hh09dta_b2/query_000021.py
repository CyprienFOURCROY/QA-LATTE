import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    
    # Merge portad and vlh on folio
    merged_df = pd.merge(df_portad, df_vlh, on="folio")
    
    # Filter households where "Feel safe at home?" is "Unsafe"
    unsafe_households = merged_df[merged_df["vlh04"] == 3]
    
    # Group by state and count the number of unsafe households
    state_counts = unsafe_households.groupby("ent").size().reset_index(name="count")
    
    # Filter states with more than 5 unsafe households
    filtered_state_counts = state_counts[state_counts["count"] > 5]
    
    # Sort by count in descending order
    sorted_state_counts = filtered_state_counts.sort_values(by="count", ascending=False)
    
    return sorted_state_counts