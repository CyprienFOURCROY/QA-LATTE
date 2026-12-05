import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    
    # Filter households where HHM owns/shares non-ag business
    filtered_df = df_nna[df_nna["nna01"] == 1]
    
    # Merge with portad table to get age information
    merged_df = pd.merge(filtered_df, df_portad, on="folio")
    
    # Calculate the average age
    avg_age = merged_df["edad"].mean()
    
    return pd.DataFrame(
        {"average_age": [avg_age]}
    )