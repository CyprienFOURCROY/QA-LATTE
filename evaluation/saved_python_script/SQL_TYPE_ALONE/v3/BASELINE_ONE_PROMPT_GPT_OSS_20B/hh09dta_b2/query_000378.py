import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_inr = tables["ii_inr"]
    df_portad = tables["ii_portad"]
    
    # Filter households where produce/sell meat in last 12 months
    df_meat = df_inr[df_inr["inr02c"] == 1].drop_duplicates(subset="folio")
    
    # Merge with household info to get state and age
    df_merged = df_meat.merge(df_portad[["folio", "ent", "edad"]], on="folio", how="left")
    
    # Compute overall average age
    overall_avg = df_merged["edad"].mean()
    
    # Compute per-state average age and count
    agg = (
        df_merged.groupby("ent")
        .agg(average_age=("edad", "mean"), count=("folio", "nunique"))
        .reset_index()
    )
    
    # Filter states with average age greater than overall average
    filtered = agg[agg["average_age"] > overall_avg]
    
    # Get top 6 states by average age
    result = (
        filtered.sort_values("average_age", ascending=False)
        .head(6)
        .reset_index(drop=True)
    )
    
    return result.rename(columns={"ent": "State"})[['State', 'average_age', 'count']]