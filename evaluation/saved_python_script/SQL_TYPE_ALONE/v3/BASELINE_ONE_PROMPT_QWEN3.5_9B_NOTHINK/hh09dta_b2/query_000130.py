import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    
    # Filter households where "HHM owns bicycles?" (ah03c) is Yes (1)
    # We join on 'folio' to get the age from ii_portad
    merged = df_ah.merge(df_portad, on='folio', how='inner')
    
    # Filter for ah03c == 1.0 (Yes)
    filtered = merged[merged['ah03c'] == 1.0]
    
    # Select relevant columns and sort by age descending
    result = filtered[['folio', 'edad']].sort_values(by='edad', ascending=False).reset_index(drop=True)
    
    return result