import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Extract the required tables
    portad = tables["ii_portad"]
    vlh = tables["ii_vlh"]
    
    # Merge the tables on the household identifier 'folio'
    merged = pd.merge(portad, vlh, on="folio", how="inner")
    
    # Filter for households where the number of times robbed in HH is greater than 0
    robbed_households = merged[merged["vlh13"] > 0]
    
    # Group by State (ent) and calculate the mean of Age Interviewed (edad)
    avg_age_by_state = robbed_households.groupby("ent")["edad"].mean().reset_index()
    
    # Sort the results by average age in descending order and select the top 5
    top_states = avg_age_by_state.sort_values(by="edad", ascending=False).head(5)
    
    return top_states