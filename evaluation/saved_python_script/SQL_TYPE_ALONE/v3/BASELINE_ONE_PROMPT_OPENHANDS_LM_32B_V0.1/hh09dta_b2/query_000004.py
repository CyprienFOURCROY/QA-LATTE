import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    
    # Filter households where HHM produces/sells dairy food
    dairy_households = df_inr[df_inr["inr02a"] == 1]
    
    # Merge with portad to get state information
    merged_df = pd.merge(dairy_households, df_portad, on="folio")
    
    # Group by state and count the number of households
    state_counts = merged_df.groupby("ent").size().reset_index(name="count")
    
    # Find the state with the highest number of dairy-selling households
    max_state = state_counts.loc[state_counts["count"].idxmax()]
    
    # Create a result dataframe
    result = pd.DataFrame({
        "state": [max_state["ent"]],
        "count": [max_state["count"]]
    })
    
    return result