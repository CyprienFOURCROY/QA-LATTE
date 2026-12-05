import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_nna = tables["ii_nna"]
    
    # Filter households where HHM owns/shares non-ag business is "Yes" (nna01 == 1)
    df_nna_yes = df_nna[df_nna["nna01"] == 1]
    
    # Merge with vlh to get total times entered rob house/business/parcel (vlh18a)
    df = df_nna_yes.merge(df_vlh[["folio", "vlh18a"]], on="folio", how="inner")
    
    # Merge with portad to get state (ent)
    df = df.merge(df_portad[["folio", "ent"]], on="folio", how="inner")
    
    # Compute overall average of vlh18a ignoring NaNs
    overall_avg = df["vlh18a"].mean()
    
    # Compute average per state
    state_avg = (
        df.groupby("ent", as_index=False)["vlh18a"]
        .mean()
        .rename(columns={"vlh18a": "average_vlh18a"})
    )
    
    # Filter states with average greater than overall average
    state_avg = state_avg[state_avg["average_vlh18a"] > overall_avg]
    
    # Get top 5 states by average
    result = state_avg.sort_values("average_vlh18a", ascending=False).head(5)
    
    return result.reset_index(drop=True)