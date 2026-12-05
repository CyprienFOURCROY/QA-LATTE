import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    
    # Filter rows where 'crh02_1' is 1.0 (Value)
    # Note: The sample shows 1.0 as float, but metadata says '1: Value'. 
    # We assume 1.0 represents the value category.
    filtered_df = df_crh[df_crh['crh02_1'] == 1.0]
    
    # Calculate the mean of 'crh03_2' (Value money paid in pesos last 12 months)
    # ignoring missing values (NaN)
    avg_value = filtered_df['crh03_2'].mean()
    
    return pd.DataFrame({"average_value_paid": [avg_value]})