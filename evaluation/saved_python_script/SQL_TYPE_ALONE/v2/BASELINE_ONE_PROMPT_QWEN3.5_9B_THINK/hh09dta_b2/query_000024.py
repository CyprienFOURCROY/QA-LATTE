import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    
    # Filter for age >= 18
    df_portad_filtered = df_portad[df_portad['edad'] >= 18]
    
    # Filter for poultry ownership = Yes (1)
    df_ah_filtered = df_ah[df_ah['ah03m'] == 1]
    
    # Merge on folio to get households that meet both criteria
    df_merged = df_portad_filtered.merge(df_ah_filtered, on='folio', how='inner')
    
    # Group by state and count households
    result = df_merged.groupby('ent').size().reset_index(name='count')
    
    # Sort by count descending
    result = result.sort_values('count', ascending=False)
    
    return result