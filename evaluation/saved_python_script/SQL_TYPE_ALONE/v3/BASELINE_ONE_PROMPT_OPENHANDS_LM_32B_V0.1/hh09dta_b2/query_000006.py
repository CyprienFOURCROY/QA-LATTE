import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    
    # Filter households with "Last 12 months money owed credit/loans" as "Value"
    crh_filtered = df_crh[df_crh["crh02_1"] == 1]
    
    # Merge with portad to get state information
    merged_df = pd.merge(crh_filtered, df_portad, on="folio")
    
    # Calculate average "Last 12 months money value in pesos owed credit/loans" per state
    avg_debt_by_state = merged_df.groupby("ent")["crh02_2"].mean().reset_index()
    
    # Filter states with average debt greater than 10000
    filtered_states = avg_debt_by_state[avg_debt_by_state["crh02_2"] > 10000]
    
    # Get count of households per state
    count_households_by_state = merged_df.groupby("ent").size().reset_index(name="count")
    
    # Merge to get both average debt and count
    result = pd.merge(filtered_states, count_households_by_state, on="ent")
    
    # Sort by average debt in descending order and take top 10
    result = result.sort_values(by="crh02_2", ascending=False).head(10)
    
    # Rename columns for clarity
    result = result.rename(columns={"ent": "state", "crh02_2": "average_debt"})
    
    return result