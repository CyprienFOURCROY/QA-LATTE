import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]
    
    # Filter for Oaxaca (ent == 20)
    df_oaxaca = df_portad[df_portad['ent'] == 20].copy()
    
    # Calculate average age for Oaxaca
    avg_age = df_oaxaca['edad'].mean()
    
    # Filter for age > average
    df_oaxaca = df_oaxaca[df_oaxaca['edad'] > avg_age]
    
    # Merge with nna table
    df_merged = df_oaxaca.merge(df_nna, on='folio', how='inner')
    
    # Filter for nna01 == 1 (Yes)
    df_merged = df_merged[df_merged['nna01'] == 1]
    
    # Merge with crh table
    df_merged = df_merged.merge(df_crh, on='folio', how='inner')
    
    # Filter for crh02_1 in [1, 2]
    df_merged = df_merged[df_merged['crh02_1'].isin([1, 2])]
    
    # Merge with vlh table
    df_merged = df_merged.merge(df_vlh, on='folio', how='inner')
    
    # Filter for vlh04 in [1, 2]
    df_merged = df_merged[df_merged['vlh04'].isin([1, 2])]
    
    # Group by crh02_1 and count
    result = df_merged.groupby('crh02_1').size().reset_index(name='count')
    
    # Sort by count descending
    result = result.sort_values('count', ascending=False)
    
    return result