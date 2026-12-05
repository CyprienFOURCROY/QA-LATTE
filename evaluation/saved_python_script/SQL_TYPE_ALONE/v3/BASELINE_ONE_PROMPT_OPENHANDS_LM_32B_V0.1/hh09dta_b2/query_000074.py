import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    
    # Filter households where age is greater than 0
    filtered_df = df_portad[df_portad["edad"] > 0]
    
    # Group by state and find the maximum age for each state
    max_age_by_state = filtered_df.groupby("ent")["edad"].max().reset_index()
    
    # Sort by maximum age in descending order and get the top 5 states
    top_5_states = max_age_by_state.sort_values(by="edad", ascending=False).head(5)
    
    # Rename columns for clarity
    top_5_states.columns = ["state", "max_age"]
    
    return top_5_states