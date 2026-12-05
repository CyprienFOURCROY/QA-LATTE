import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_nna = tables["ii_nna"]
    df_ah = tables["ii_ah"]
    
    # Filter households whose "HHM owns/shares non-ag business" is "Yes"
    df_filtered = df_nna[df_nna["nna01"] == 1]
    
    # Compute average "Value electronic device" for these households
    avg_value_electronic_device = df_ah.groupby("folio")["ah04e_2"].mean().dropna()
    
    # Merge the average values with the filtered households
    df_merged = pd.merge(df_filtered, avg_value_electronic_device, left_on="folio", right_index=True)
    
    # Filter households whose "Value electronic device" is greater than the average
    df_result = df_merged[df_merged["ah04e_2"] > df_merged["ah04e_2_x"]]
    
    # Select only the required columns
    df_result = df_result[["folio", "ah04e_2"]]
    
    return df_result