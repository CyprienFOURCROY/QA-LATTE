import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_nna = tables["ii_nna"]
    
    # Calculate average age
    avg_age = df_portad["edad"].mean()
    
    # Filter households where HHM owns/shares non-ag business is "Yes" (1)
    # and Total times entered rob house/business/parcel since 2005 > 0
    # and Age Interviewed > average age
    # We join on 'folio'
    
    # First, filter df_nna for nna01 == 1
    df_nna_filtered = df_nna[df_nna["nna01"] == 1]
    
    # Filter df_vlh for vlh18a > 0
    df_vlh_filtered = df_vlh[df_vlh["vlh18a"] > 0]
    
    # Merge nna and vlh on folio
    df_merged = df_nna_filtered.merge(df_vlh_filtered, on="folio", how="inner")
    
    # Merge with portad to get age
    df_final = df_merged.merge(df_portad, on="folio", how="inner")
    
    # Filter for age > average age
    df_final = df_final[df_final["edad"] > avg_age]
    
    # Select required columns
    result = df_final[["folio", "edad", "nna01", "vlh18a"]]
    
    # Sort by age descending and take top 9
    result = result.sort_values(by="edad", ascending=False).head(9)
    
    return result