import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_nna = tables["ii_nna"]
    df_vlh = tables["ii_vlh"]
    df_crh = tables["ii_crh"]
    
    # Filter households whose "HHM owns/shares non-ag business" is "Yes"
    households_with_business = df_nna[df_nna["nna01"] == 1]
    
    # Filter households with valid "Total times entered rob house/business/parcel since 2005"
    valid_households = households_with_business[~pd.isnull(households_with_business["vlh18a"])]
    
    # Compute average "Total times entered rob house/business/parcel since 2005" over these households
    avg_total_times = valid_households["vlh18a"].mean()
    
    # Filter households whose "Total times entered rob house/business/parcel since 2005" is greater than the average
    households_to_return = valid_households[valid_households["vlh18a"] > avg_total_times]
    
    # Select required columns
    result = households_to_return[["folio", "ent", "vlh18a"]]
    
    return result