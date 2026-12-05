import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_nna = tables["ii_nna"]
    
    # Filter for Oaxaca (ent == 20)
    df_oaxaca = df_portad[df_portad['ent'] == 20]
    
    # Merge with vlh to check safety
    df_merged = df_oaxaca.merge(df_vlh, on='folio')
    
    # Filter for "Very safe" (1) or "Safe" (2)
    df_safe = df_merged[(df_merged['vlh04'] == 1) | (df_merged['vlh04'] == 2)]
    
    # Merge with nna to check business ownership
    df_final = df_safe.merge(df_nna, on='folio')
    
    # Filter for "No" (2) on HHM owns/shares non-ag business
    df_no_business = df_final[df_final['nna01'] == 2]
    
    # Calculate average age
    avg_age = df_no_business['edad'].mean()
    
    return pd.DataFrame({"average_age": [avg_age]})