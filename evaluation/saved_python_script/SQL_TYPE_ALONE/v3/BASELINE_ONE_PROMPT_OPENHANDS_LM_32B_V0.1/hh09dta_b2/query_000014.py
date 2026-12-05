import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # Filter households with number of times robbed in HH greater than 0
    robbed_households = df_vlh[df_vlh["vlh13"] > 0]["folio"].unique()

    # Get the corresponding portad data for these households
    filtered_portad = df_portad[df_portad["folio"].isin(robbed_households)]

    # Group by state and calculate the average age
    avg_age_by_state = filtered_portad.groupby("ent")["edad"].mean().reset_index()
    
    # Sort by average age in descending order and get the top 5 states
    top_states = avg_age_by_state.sort_values(by="edad", ascending=False).head(5)
    
    # Rename columns for clarity
    top_states.columns = ["state", "average_age"]
    
    return top_states