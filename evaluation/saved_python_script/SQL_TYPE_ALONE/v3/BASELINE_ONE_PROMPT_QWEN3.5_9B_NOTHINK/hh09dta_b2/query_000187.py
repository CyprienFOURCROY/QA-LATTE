import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    
    # Filter for Individual ID "01" and State "Oaxaca" (ent=20)
    # Note: The sample shows 'ls' as '02', '01'. We assume '01' is the string '01'.
    # The state Oaxaca corresponds to ent=20 based on the metadata.
    mask_01_oaxaca = (df_portad['ls'] == '01') & (df_portad['ent'] == 20)
    df_01_oaxaca = df_portad[mask_01_oaxaca]
    
    # Compute average age for this subset
    avg_age = df_01_oaxaca['edad'].mean()
    
    # Filter for Individual ID "01" and HHM owns/shares non-ag business is "Yes" (nna01=1)
    mask_01_business = (df_portad['ls'] == '01') & (df_nna['nna01'] == 1)
    df_01_business = df_portad.merge(df_nna, on='folio', how='inner')
    df_01_business = df_01_business[mask_01_business]
    
    # Filter for Age > average age
    df_result = df_01_business[df_01_business['edad'] > avg_age]
    
    # Return all recorded information
    return df_result