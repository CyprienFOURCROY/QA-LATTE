import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_in = tables["ii_in"]
    
    # Merge tables on folio
    df_merged = df_portad.merge(df_su, on='folio', how='inner')
    df_merged = df_merged.merge(df_in, on='folio', how='inner')
    
    # Filter households where HHM owns/shares non-ag business is "Yes" (nna01 == 1)
    # Note: nna01 is in ii_nna, so we need to merge that table first
    df_nna = tables["ii_nna"]
    df_merged = df_merged.merge(df_nna, on='folio', how='inner')
    
    # Filter for nna01 == 1 (Yes)
    df_filtered = df_merged[df_merged['nna01'] == 1.0]
    
    # Calculate average "Amount received directly PROCAMPO" (in02a2) for these households
    # Ignore missing values
    avg_procampo = df_filtered['in02a2'].mean()
    
    # Filter the original merged dataset (all households) for:
    # 1. Amount received directly PROCAMPO (in02a2) > 0
    # 2. Amount received directly PROCAMPO (in02a2) > avg_procampo
    result = df_merged[
        (df_merged['in02a2'] > 0) & 
        (df_merged['in02a2'] > avg_procampo)
    ][['folio', 'in02a2']]
    
    return result