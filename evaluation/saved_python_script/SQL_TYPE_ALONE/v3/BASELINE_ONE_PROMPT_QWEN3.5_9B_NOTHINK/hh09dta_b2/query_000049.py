import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    
    # Filter households where "HHM owns/shares non-ag business" is "Yes" (nna01 == 1)
    # Note: The sample shows nna01 as 2.0 for '000010AP00' and 1.0 for '000010BP03'.
    # Metadata says: 1: Yes, 2: No.
    # So we filter for nna01 == 1.
    filtered_nna = df_nna[df_nna['nna01'] == 1.0]
    
    # Merge with portad to get 'ent' (State) and 'edad' (Age)
    merged = df_portad.merge(filtered_nna, on='folio', how='inner')
    
    # Group by State ('ent') and calculate average Age ('edad')
    result = merged.groupby('ent')['edad'].mean().reset_index()
    result.columns = ['State', 'average_age']
    
    return result