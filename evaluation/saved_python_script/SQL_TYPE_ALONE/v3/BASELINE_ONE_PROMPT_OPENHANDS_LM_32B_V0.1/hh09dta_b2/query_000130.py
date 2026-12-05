import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]
    
    # Filter households where HHM owns bicycles
    households_with_bicycles = df_ah[df_ah["ah03c"] == 1]
    
    # Merge with portad table to get age information
    merged_df = pd.merge(households_with_bicycles, df_portad, on="folio")
    
    # Sort by age in descending order
    sorted_df = merged_df.sort_values(by="edad", ascending=False)
    
    # Select required columns
    result = sorted_df[["folio", "edad"]]
    
    return result