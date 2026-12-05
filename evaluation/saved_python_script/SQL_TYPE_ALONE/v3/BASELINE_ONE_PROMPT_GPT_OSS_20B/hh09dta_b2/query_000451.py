import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    
    # Filter households with Individual ID "01"
    df_portad_filtered = df_portad[df_portad["ls"] == "01"]
    
    # Filter households where "House window bars street?" is "Yes" (value 1)
    df_vlh_filtered = df_vlh[df_vlh["vlh07b"] == 1]
    
    # Merge on household ID (folio)
    df_merged = pd.merge(df_portad_filtered, df_vlh_filtered, on="folio", how="inner")
    
    # Group by state (ent) and compute count and average year
    result = (
        df_merged
        .groupby("ent")
        .agg(
            count=("folio", "size"),
            avg_year=("vlh02_2", "mean")
        )
        .reset_index()
    )
    
    # Keep only groups with at least 50 households
    result = result[result["count"] >= 50]
    
    # Sort by count descending
    result = result.sort_values("count", ascending=False).reset_index(drop=True)
    
    return result[['ent', 'count', 'avg_year']]