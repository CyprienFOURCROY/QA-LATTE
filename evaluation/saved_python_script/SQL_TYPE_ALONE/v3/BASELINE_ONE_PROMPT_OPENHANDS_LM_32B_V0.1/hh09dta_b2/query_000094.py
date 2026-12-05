import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    
    # Filter households where HHM owns/shares non-ag business is "Yes"
    filtered_households = df_nna[df_nna["nna01"] == 1]["folio"]
    
    # Get the corresponding rows from df_portad
    filtered_portad = df_portad[df_portad["folio"].isin(filtered_households)]
    
    # Group by state and calculate the average age
    avg_age_by_state = filtered_portad.groupby("ent")["edad"].mean().reset_index()
    
    # Sort by average age in descending order and get the top 5 states
    top_5_states = avg_age_by_state.sort_values(by="edad", ascending=False).head(5)
    
    # Rename columns for clarity
    top_5_states.columns = ["state", "average_age"]
    
    return top_5_states