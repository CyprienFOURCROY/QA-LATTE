import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    
    # Filter households where age is greater than 40 and feel unsafe at home
    unsafe_households = df_portad[(df_portad["edad"] > 40) & (df_portad["ls"] == "01") & (df_portad["rel"] == 20.0)]
    
    # Merge with income table to get the amount received from other government programs
    merged_df = unsafe_households.merge(df_in, on="folio")
    
    # Filter households where amount received from other government programs is greater than 0
    filtered_df = merged_df[merged_df["in02a10"] > 0]
    
    # Calculate the average amount received from other government programs
    avg_amount = filtered_df["in02a10"].mean()
    
    # Return the result as a DataFrame
    return pd.DataFrame({"average_other_gov_program": [avg_amount]})