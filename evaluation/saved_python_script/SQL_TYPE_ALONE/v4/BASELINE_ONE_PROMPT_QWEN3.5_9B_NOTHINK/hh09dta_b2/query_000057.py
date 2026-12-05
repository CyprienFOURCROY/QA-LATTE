import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    
    # Filter for "Last 12 months HHM produce/sell crafts" == Yes (1)
    # inr02f corresponds to crafts
    mask_crafts = df_portad["inr02f"] == 1.0
    
    # Filter for "Last 12 months number non-ag business owned/shared" > 0
    # nna02 corresponds to this metric
    mask_nna = df_nna["nna02"] > 0.0
    
    # Merge the two conditions
    # We need to join on 'folio'
    merged = df_portad[mask_crafts].merge(
        df_nna[mask_nna], 
        on="folio", 
        how="inner"
    )
    
    # Group by State ('ent')
    grouped = merged.groupby("ent")["nna02"].agg(["mean", "count"])
    
    # Rename columns for clarity (optional but good practice)
    grouped.columns = ["average_nna", "household_count"]
    
    # Filter for average > 1
    filtered = grouped[grouped["average_nna"] > 1.0]
    
    # Sort by average_nna descending
    sorted_df = filtered.sort_values(by="average_nna", ascending=False)
    
    # Select only the required columns
    result = sorted_df[["average_nna", "household_count"]]
    
    return result