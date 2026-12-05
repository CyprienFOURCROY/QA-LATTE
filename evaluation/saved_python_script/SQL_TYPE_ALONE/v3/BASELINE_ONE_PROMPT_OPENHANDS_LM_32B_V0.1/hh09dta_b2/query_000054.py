import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households where age is greater than 60
    filtered_portad = df_portad[df_portad["edad"] > 60]
    
    # Merge with the income table to get the amount received from other government programs
    merged_df = pd.merge(filtered_portad, df_in, on="folio", how="left")
    
    # Fill missing values in 'in02a10' with 0
    merged_df["in02a10"] = merged_df["in02a10"].fillna(0)
    
    # Group by state and calculate the average amount received from other government programs
    result = merged_df.groupby("ent")["in02a10"].mean().reset_index()
    
    return result