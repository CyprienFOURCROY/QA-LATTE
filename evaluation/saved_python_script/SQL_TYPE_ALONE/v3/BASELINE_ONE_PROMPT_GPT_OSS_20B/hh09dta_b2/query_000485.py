import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_inr = tables["ii_inr"]
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]
    
    # Filter households where last 12 months HHM produce/sell dairy food is Yes (value 1)
    eligible_folios = df_inr.loc[df_inr["inr02a"] == 1, "folio"]
    
    # Merge with portad to get age and filter top 8 by age
    df_portad_filtered = df_portad[df_portad["folio"].isin(eligible_folios)].copy()
    df_portad_filtered = df_portad_filtered.sort_values("edad", ascending=False).head(8)
    
    # Keep only the folios of the top 8 households
    top_folios = df_portad_filtered["folio"]
    
    # Drop duplicate ls columns from other tables
    df_se = df_se.drop(columns=["ls"])
    df_in = df_in.drop(columns=["ls"])
    df_ah = df_ah.drop(columns=["ls"])
    
    # Merge all tables on folio
    result = df_portad_filtered.merge(df_se, on="folio", how="left")
    result = result.merge(df_in, on="folio", how="left")
    result = result.merge(df_ah, on="folio", how="left")
    
    return result