import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    
    # Calculate the average age across all households
    avg_age = df_portad["edad"].mean()
    
    # Filter households where Age Interviewed > average age
    # and HHM owns/shares non-ag business is "Yes" (nna01 == 1)
    # We join on 'folio' and filter based on conditions
    merged_df = df_portad.merge(df_nna, on="folio", how="inner")
    
    # Apply filters
    # 1. edad > avg_age
    # 2. nna01 == 1 (Yes)
    # 3. Ignore missing values (dropna)
    filtered_df = merged_df[
        (merged_df["edad"] > avg_age) & 
        (merged_df["nna01"] == 1)
    ].dropna(subset=["nna02"])
    
    # Calculate the average of "Last 12 months number non-ag business owned/shared" (nna02)
    if len(filtered_df) > 0:
        result_avg = filtered_df["nna02"].mean()
    else:
        result_avg = np.nan
    
    return pd.DataFrame({"average_nna_count": [result_avg]})