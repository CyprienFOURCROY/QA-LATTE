import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_inr = tables["ii_inr"]
    
    # Filter households that produce/sell dairy food
    dairy_households = df_inr[df_inr["inr02a"] == 1]
    
    # Merge with ah table to get electronic device values
    merged_df = pd.merge(dairy_households, df_ah, on=["folio", "ls"])
    
    # Replace NaN values with 0 for electronic device value
    merged_df["ah04e_2"] = merged_df["ah04e_2"].fillna(0)
    
    # Calculate the average value of electronic devices
    avg_value = merged_df["ah04e_2"].mean()
    
    return pd.DataFrame({"average_electronic_device_value": [avg_value]})