import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_portad = tables["ii_portad"]
    
    # Filter households with 'Last 12 months money owed credit/loans' == 'Value'
    df_crh_filtered = df_crh[df_crh["crh02_1"] == 1]
    households = df_crh_filtered["folio"].unique()
    
    # Compute average age per household
    df_hh_age = (
        df_portad[df_portad["folio"].isin(households)]
        .groupby("folio")["edad"]
        .mean()
        .reset_index(name="avg_age")
    )
    
    # Get state per household (same for all individuals in a household)
    df_hh_state = (
        df_portad[df_portad["folio"].isin(households)]
        .groupby("folio")["ent"]
        .first()
        .reset_index(name="ent")
    )
    
    # Merge household age and state
    df_hh = df_hh_age.merge(df_hh_state, on="folio")
    
    # Overall average age across these households
    overall_avg = df_hh["avg_age"].mean()
    
    # Average age per state
    df_state_avg = (
        df_hh.groupby("ent")["avg_age"]
        .mean()
        .reset_index(name="average_age")
    )
    
    # Filter states with average age greater than overall average
    df_state_filtered = df_state_avg[df_state_avg["average_age"] > overall_avg]
    
    # Sort by average age descending and take top 5
    result = (
        df_state_filtered.sort_values("average_age", ascending=False)
        .head(5)
        .reset_index(drop=True)
    )
    
    # Rename column to match question wording
    result = result.rename(columns={"ent": "State"})
    
    return result