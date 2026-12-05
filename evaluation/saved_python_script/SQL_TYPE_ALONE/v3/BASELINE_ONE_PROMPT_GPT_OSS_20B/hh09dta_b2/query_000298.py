import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_se = tables["ii_se"]
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]
    
    # Filter households with lost viv/neg natural disaster = Yes
    df_se_filtered = df_se[df_se["se01d"] == 1]
    
    # Filter households with HHM owns motor car = Yes
    df_ah_filtered = df_ah[df_ah["ah03d1"] == 1]
    
    # Merge on folio and ls
    df_merged = pd.merge(df_se_filtered, df_ah_filtered, on=["folio", "ls"], how="inner")
    
    # Merge with portad to get edad and ent
    df_merged = pd.merge(df_merged, df_portad[["folio", "ls", "edad", "ent"]], on=["folio", "ls"], how="inner")
    
    # Drop rows with missing edad
    df_merged = df_merged.dropna(subset=["edad"])
    
    # Compute mean age per household
    df_household = df_merged.groupby(["folio", "ent"], as_index=False)["edad"].mean()
    
    # Aggregate by state
    df_state = df_household.groupby("ent", as_index=False).agg(
        average_age=("edad", "mean"),
        count=("folio", "count")
    )
    
    # Keep states with at least 2 households
    df_state = df_state[df_state["count"] >= 2]
    
    # Sort by average age descending and take top 5
    df_state = df_state.sort_values(by="average_age", ascending=False).head(5)
    
    return df_state