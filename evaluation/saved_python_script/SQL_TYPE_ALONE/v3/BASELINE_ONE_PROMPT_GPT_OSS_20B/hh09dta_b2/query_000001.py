import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_su = tables["ii_su"]
    
    # Merge tables on household ID
    merged = df_su.merge(df_crh, on="folio", how="inner").merge(df_portad, on="folio", how="inner")
    
    # Filter households with owned land
    filtered = merged[merged["su021"] == 1]
    
    # Group by state and compute average debt and count
    result = (
        filtered
        .groupby("ent")
        .agg(
            average_crh04_2=("crh04_2", "mean"),
            count=("folio", "size")
        )
        .reset_index()
    )
    
    # Keep states with average > 5000 and take top 5
    result = (
        result[result["average_crh04_2"] > 5000]
        .sort_values("average_crh04_2", ascending=False)
        .head(5)
        .reset_index(drop=True)
    )
    
    return result