import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    
    # Filter households where "HHM owns electronic device?" is "Yes"
    # In ii_ah, column 'ah03e' corresponds to "HHM owns electronic device?"
    # Possible values: 1: Yes, 3: No
    mask_electronic = df_ah['ah03e'] == 1.0
    
    # Filter df_portad to only include households present in the filtered df_ah
    # We join on 'folio'
    df_filtered = df_portad.merge(
        df_ah[mask_electronic][['folio']], 
        on='folio', 
        how='inner'
    )
    
    # Group by 'ent' (State) and calculate the average of 'edad' (Age Interviewed)
    result = df_filtered.groupby('ent')['edad'].mean().reset_index()
    result.columns = ['State', 'average_age']
    
    return result