import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]
    
    # Filter for Oaxaca (ent=20) and edad >= 18
    df_portad_filtered = df_portad[(df_portad['ent'] == 20) & (df_portad['edad'] >= 18)]
    
    # Join with ii_crh on folio
    df_merged = df_portad_filtered.merge(df_crh, on='folio', how='inner')
    
    # Filter for crh02_1 = 1 (Value) and crh02_2 > 0
    df_crh_filtered = df_merged[(df_merged['crh02_1'] == 1) & (df_merged['crh02_2'] > 0)]
    
    # Calculate average of crh02_2 for these filtered households
    avg_crh02_2 = df_crh_filtered['crh02_2'].mean()
    
    # Join with ii_vlh on folio
    df_merged_vlh = df_crh_filtered.merge(df_vlh, on='folio', how='inner')
    
    # Filter for crh02_2 >= average AND vlh04 in [1, 2] (Very safe or Safe)
    df_final = df_merged_vlh[
        (df_merged_vlh['crh02_2'] >= avg_crh02_2) & 
        (df_merged_vlh['vlh04'].isin([1, 2]))
    ]
    
    # Group by vlh04 and count
    result = df_final.groupby('vlh04').size().reset_index(name='count')
    
    # Sort by count descending
    result = result.sort_values('count', ascending=False)
    
    return result