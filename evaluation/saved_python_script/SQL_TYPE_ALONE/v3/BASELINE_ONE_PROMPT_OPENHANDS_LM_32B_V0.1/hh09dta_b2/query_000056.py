import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Filter households where the value of electronic device is "Yes"
    filtered_ah = df_ah[df_ah["ah03e"] == 1.0]
    
    # Merge with portad to get state information
    merged_df = pd.merge(filtered_ah, df_portad, on="folio")
    
    # Calculate the average value of electronic devices per state
    result = (
        merged_df
        .groupby("ent")
        .agg({"ah04e_2": ["mean", "count"]})
        .reset_index()
    )
    
    # Rename columns for clarity
    result.columns = ["state", "average_value", "household_count"]
    
    # Filter states with at least 10 households
    result = result[result["household_count"] >= 10]
    
    # Sort by average value in descending order
    result = result.sort_values(by="average_value", ascending=False)
    
    # Get the top 5 states
    result = result.head(5)
    
    return result