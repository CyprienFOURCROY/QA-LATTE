import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    
    # Filter for Individual ID "01" in portad
    # Note: 'ls' is object type, so we compare as string or ensure exact match
    df_portad_01 = df_portad[df_portad['ls'] == '01']
    
    # Filter for HHM owns/shares non-ag business = "Yes" (nna01 == 1) in nna
    # Note: 'nna01' is float32, so we check for 1.0
    df_nna_yes = df_nna[df_nna['nna01'] == 1.0]
    
    # Merge the two filtered datasets on 'folio'
    merged = df_portad_01.merge(df_nna_yes, on='folio', how='inner')
    
    # Calculate the average age for this specific subset
    avg_age = merged['edad'].mean()
    
    # Filter the original '01' subset for ages greater than the calculated average
    result = df_portad_01[df_portad_01['edad'] > avg_age]
    
    # Select and rename columns as requested: "Household ID" and "State"
    # 'folio' -> Household ID, 'ent' -> State
    result = result[['folio', 'ent']]
    
    return result