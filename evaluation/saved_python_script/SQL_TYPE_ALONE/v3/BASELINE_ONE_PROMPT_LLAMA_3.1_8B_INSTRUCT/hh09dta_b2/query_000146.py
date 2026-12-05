import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]
    
    # Filter households where "Feel safe at home?" is "Very safe" or "Safe"
    safe_households = df_in[(df_in["inr04g_1"] == 1) | (df_in["inr04g_1"] == 2)]
    
    # Merge with ii_portad to get "Age Interviewed"
    safe_households = pd.merge(safe_households, df_portad, on="folio")
    
    # Group by "State" and calculate average "Age Interviewed"
    state_avg_age = safe_households.groupby("ent")["edad"].mean().reset_index()
    
    # Filter states with at least 3 households
    state_avg_age = state_avg_age[state_avg_age["edad"].count() >= 3]
    
    # Sort by average "Age Interviewed" in descending order and select top 5
    top_states = state_avg_age.sort_values("edad", ascending=False).head(5)
    
    # Calculate the number of households for each state
    top_states["count"] = safe_households.groupby("ent")["folio"].count()
    
    # Return the top 5 states with their average "Age Interviewed" and the number of households
    return top_states[["ent", "edad", "count"]]