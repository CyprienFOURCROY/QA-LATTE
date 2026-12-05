import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_se = tables["ii_se"]
    
    # Filter households for which the answer to "HHM owns motor vehicle?" is "Yes" and 
    # for which the answer to "Last 5 years HH: disease/accident/hospital HHM?" is "Yes"
    filtered_df = df_ah[(df_ah["ah03d"] == 1) & (df_se["se01b"] == 1)]
    
    # Merge the filtered households with the ii_portad table
    merged_df = pd.merge(filtered_df, tables["ii_portad"], on=["folio", "ls"])
    
    # Compute the average "Value motor vehicle" (ignoring missing values)
    avg_value_motor_vehicle = merged_df["ah04d_2"].dropna().mean()
    
    # Filter households for which the "Value motor vehicle" is less than the average
    result_df = merged_df[merged_df["ah04d_2"] < avg_value_motor_vehicle]
    
    # Return all recorded information for these households
    return result_df