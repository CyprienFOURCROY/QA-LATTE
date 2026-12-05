import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_su = tables["ii_su"]
    df_in = tables["ii_in"]
    df_portad = tables["ii_portad"]
    
    # Select households where HHM uses a plot/land for showing/farming/vegetable
    df_su_yes = df_su[df_su["su01"] == 1]
    
    # Merge with household info to get state
    df_merge = df_su_yes.merge(df_portad[["folio", "ent"]], on="folio", how="inner")
    
    # Merge with income data to get amount received directly Other Government Program
    df_merge = df_merge.merge(df_in[["folio", "in02a10"]], on="folio", how="inner")
    
    # Compute average per state, ignoring NaNs
    df_group = (
        df_merge.groupby("ent")["in02a10"]
        .mean()
        .reset_index(name="average_in02a10")
    )
    
    # Filter states with average > 0
    df_filtered = df_group[df_group["average_in02a10"] > 0]
    
    # Get top 5 states by average descending
    df_top5 = df_filtered.sort_values("average_in02a10", ascending=False).head(5)
    
    return df_top5