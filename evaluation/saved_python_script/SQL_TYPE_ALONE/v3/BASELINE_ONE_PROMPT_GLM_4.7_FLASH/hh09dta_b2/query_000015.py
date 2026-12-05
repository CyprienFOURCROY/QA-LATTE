import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Filter ii_nna for households where HHM owns/shares non-ag business (nna01 == 1)
    df_nna = tables["ii_nna"]
    df_nna_yes = df_nna[df_nna["nna01"] == 1]
    
    # Get the unique folios of these households
    target_folios = df_nna_yes["folio"].unique()
    
    # Filter ii_portad to get the age for these specific households
    df_portad = tables["ii_portad"]
    df_filtered = df_portad[df_portad["folio"].isin(target_folios)]
    
    # Calculate the average age
    avg_age = df_filtered["edad"].mean()
    
    # Return the result as a DataFrame
    return pd.DataFrame({"average_age": [avg_age]})