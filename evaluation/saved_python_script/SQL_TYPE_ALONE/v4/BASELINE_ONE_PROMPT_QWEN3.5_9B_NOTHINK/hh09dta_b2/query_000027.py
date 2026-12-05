import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_se = tables["ii_se"]
    df_nna = tables["ii_nna"]
    df_su = tables["ii_su"]

    # Filter 1: "HHM owns electronic device?" is "Yes" (ah03e == 1)
    # Filter 2: "Last 5 years HH: lost viv/neg natural disaster" is "No" (se01d == 3)
    # Filter 3: "# Parcels/someone else's land" > 0 (su022 > 0)
    
    # Start with the most detailed table (ii_ah) to ensure we have the asset data
    # Then join others on 'folio'
    
    # Create a mask for the conditions
    mask_ah = df_ah['ah03e'] == 1.0
    mask_se = df_se['se01d'] == 3.0
    mask_su = df_su['su022'] > 0.0
    
    # Merge all tables on 'folio'
    # We assume 1-to-1 relationship based on N_ROWS being identical
    merged = df_ah.merge(df_se, on='folio', how='inner')
    merged = merged.merge(df_su, on='folio', how='inner')
    merged = merged.merge(df_nna, on='folio', how='inner')
    
    # Apply filters
    filtered = merged[mask_ah & mask_se & mask_su]
    
    # Calculate the required metrics for "Last 12 months number non-ag business owned/shared" (nna02)
    # Ignore missing values (NaN)
    nna02 = filtered['nna02']
    
    # Count households with a recorded value (not NaN)
    count_recorded = nna02.notna().sum()
    
    # Calculate average ignoring missing values
    avg_nna02 = nna02.mean()
    
    # Prepare result
    result = pd.DataFrame({
        "average_nna02": [avg_nna02],
        "count_recorded_nna02": [count_recorded]
    })
    
    return result