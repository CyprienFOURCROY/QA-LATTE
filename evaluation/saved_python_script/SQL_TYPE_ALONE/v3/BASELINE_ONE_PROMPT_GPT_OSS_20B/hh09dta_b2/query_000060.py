import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]
    
    # Filter households that feel safe at home
    safe_folios = df_vlh[df_vlh["vlh04"].isin([1, 2])]["folio"]
    
    # Filter households with "Last 12 months money owed credit/loans" = Value
    crh_filtered = df_crh[df_crh["crh02_1"] == 1]
    
    # Keep only households that are both safe and have value debts
    merged = crh_filtered.merge(safe_folios.to_frame(name="folio"), on="folio", how="inner")
    
    # Merge with portad to get state
    merged = merged.merge(df_portad[["folio", "ent"]], on="folio", how="left")
    
    # Compute average crh04_2 per state, ignoring NaNs
    result = (
        merged.groupby("ent")["crh04_2"]
        .mean()
        .reset_index()
        .rename(columns={"crh04_2": "average_crh04_2"})
        .sort_values("average_crh04_2", ascending=False)
        .head(5)
    )
    
    return result