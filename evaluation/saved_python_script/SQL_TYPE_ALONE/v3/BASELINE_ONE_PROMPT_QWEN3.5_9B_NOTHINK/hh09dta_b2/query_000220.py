import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_vlh = tables["ii_vlh"]
    
    # Filter for households where "HHM owns motor vehicle?" is "Yes"
    # Column: ah03d
    mask_vehicle = df_ah["ah03d"] == 1.0
    
    # Filter for households where "Do you know family/friend who has been robbed house/business in the last 5 years?" is "Yes"
    # Column: vlh08a
    mask_robbed = df_vlh["vlh08a"] == 1.0
    
    # Combine masks
    combined_mask = mask_vehicle & mask_robbed
    
    # Count the number of households (rows in ii_ah or ii_vlh that match)
    # Since ii_ah and ii_vlh have the same number of rows and are linked by folio/ls, we can count rows in either
    count = combined_mask.sum()
    
    return pd.DataFrame({"total_households": [count]})