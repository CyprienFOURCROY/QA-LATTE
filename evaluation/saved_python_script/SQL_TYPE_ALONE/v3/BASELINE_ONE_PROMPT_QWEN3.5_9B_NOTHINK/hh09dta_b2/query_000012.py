import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    
    # Map state code to name
    state_map = {
        20: "Oaxaca"
    }
    
    # Filter for Oaxaca
    df_oaxaca = df_portad[df_portad["ent"] == 20].copy()
    
    # Merge with nna to get business ownership
    df_merged = df_oaxaca.merge(df_nna, on="folio", how="left")
    
    # Define the two groups
    # Group 1: HHM owns/shares non-ag business is "Yes" (nna01 == 1)
    group_yes = df_merged[df_merged["nna01"] == 1]
    
    # Group 2: HHM owns/shares non-ag business is "No" (nna01 == 2)
    group_no = df_merged[df_merged["nna01"] == 2]
    
    # Calculate average age for Group 2
    avg_age_no = group_no["edad"].mean()
    
    # Filter Group 1 where age > avg_age_no
    result = group_yes[group_yes["edad"] > avg_age_no][["folio", "edad", "nna01"]]
    
    # Rename columns to match request
    result = result.rename(columns={"nna01": "HHM owns/shares non-ag business"})
    
    return result