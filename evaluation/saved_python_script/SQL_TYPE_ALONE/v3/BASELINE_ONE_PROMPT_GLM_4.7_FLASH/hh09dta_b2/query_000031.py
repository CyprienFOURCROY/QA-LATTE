import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Extract the necessary tables
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    
    # Merge the tables on 'folio' to combine state, age, and robbery data
    df = pd.merge(df_portad, df_vlh, on="folio", how="inner")
    
    # Group by State (ent) and calculate the required metrics
    # mean() ignores NaN values as requested
    result = df.groupby("ent").agg(
        avg_robbery=("vlh18a", "mean"),
        avg_age=("edad", "mean"),
        num_households=("folio", "count")
    )
    
    # Filter for states where the average robbery count is greater than 0.05
    result = result[result["avg_robbery"] > 0.05]
    
    # Sort by average robbery count in descending order
    result = result.sort_values(by="avg_robbery", ascending=False)
    
    return result