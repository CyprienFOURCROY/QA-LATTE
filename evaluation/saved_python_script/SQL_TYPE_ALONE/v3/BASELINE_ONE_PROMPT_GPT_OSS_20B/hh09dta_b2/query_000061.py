import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]
    
    # Households with at least one electronic device
    households_elec = df_ah.loc[df_ah["ah04e_1"] == 1, "folio"].unique()
    
    # Filter portad for those households
    df_portad_elec = df_portad[df_portad["folio"].isin(households_elec)]
    
    # Average age per household
    avg_age_per_household = (
        df_portad_elec.groupby("folio")["edad"]
        .mean()
        .reset_index(name="avg_age")
    )
    
    # State per household (take first occurrence)
    state_per_household = (
        df_portad_elec.groupby("folio")["ent"]
        .first()
        .reset_index(name="ent")
    )
    
    # Merge household info
    df_household = pd.merge(avg_age_per_household, state_per_household, on="folio")
    
    # Aggregate by state
    df_state = (
        df_household.groupby("ent")
        .agg(average_age=("avg_age", "mean"), household_count=("folio", "count"))
        .reset_index()
    )
    
    # Filter states with at least 50 households
    df_state_filtered = df_state[df_state["household_count"] >= 50]
    
    # Top 10 states by highest average age
    result = (
        df_state_filtered.sort_values("average_age", ascending=False)
        .head(10)
        .reset_index(drop=True)
    )
    
    # Rename columns for clarity
    result = result.rename(columns={"ent": "State"})
    
    return result