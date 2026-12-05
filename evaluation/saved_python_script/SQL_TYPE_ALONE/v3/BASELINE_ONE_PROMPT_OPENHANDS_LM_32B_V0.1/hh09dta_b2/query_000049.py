import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    
    # Filter households where HHM owns/shares non-ag business
    households_with_business = df_nna[df_nna["nna01"] == 1]["folio"]
    
    # Merge with portad to get age and state information
    merged_df = df_portad[df_portad["folio"].isin(households_with_business)]
    
    # Group by state and calculate average age
    result = merged_df.groupby("ent")["edad"].mean().reset_index()
    
    return result