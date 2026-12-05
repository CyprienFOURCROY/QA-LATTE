import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    
    # Merge the two tables on 'folio'
    merged_df = pd.merge(df_portad, df_nna, on='folio', how='inner')
    
    # Filter rows where 'nna01' (HHM owns/shares non-ag business) is 1 (Yes)
    # Note: The schema shows 'nna01' as float32, and metadata says 1: Yes, 2: No.
    filtered_df = merged_df[merged_df['nna01'] == 1.0]
    
    # Calculate the average of 'edad' (Age Interviewed)
    if len(filtered_df) > 0:
        avg_age = filtered_df['edad'].mean()
    else:
        avg_age = np.nan
    
    return pd.DataFrame({"average_age": [avg_age]})