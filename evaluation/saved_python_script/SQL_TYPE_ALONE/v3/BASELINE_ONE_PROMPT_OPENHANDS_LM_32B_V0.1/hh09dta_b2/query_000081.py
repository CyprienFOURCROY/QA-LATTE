import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    
    # Filter households where HHM does not own a living house
    no_living_house = df_ah[df_ah["ah03a"] == 3]
    
    # Merge with portad to get age and state information
    merged_df = pd.merge(no_living_house, df_portad, on=["folio", "ls"])
    
    # Group by state and calculate average age and count
    result = merged_df.groupby("ent").agg({"edad": ["mean", "count"]})
    
    # Rename columns for clarity
    result.columns = ["avg_age", "count"]
    
    # Filter states with at least 20 households
    result = result[result["count"] >= 20]
    
    # Sort by average age in descending order
    result = result.sort_values(by="avg_age", ascending=False)
    
    # Get the top 5 states
    top_5 = result.head(5)
    
    # Reset index to make state a column
    top_5 = top_5.reset_index()
    
    return top_5