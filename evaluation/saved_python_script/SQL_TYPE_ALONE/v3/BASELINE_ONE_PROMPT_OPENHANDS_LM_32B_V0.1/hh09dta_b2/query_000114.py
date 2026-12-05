import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    
    # Filter households with positive "Amount received directly Other Government Program"
    filtered_df = df_in[df_in["in02a10"] > 0]
    
    # Merge with portad to get state information
    merged_df = pd.merge(filtered_df, df_portad[["folio", "ent"]], on="folio")
    
    # Group by state and calculate the mean of "Amount received directly Other Government Program"
    result = merged_df.groupby("ent")["in02a10"].mean().reset_index()
    
    # Sort by mean in descending order and take the top 5
    result = result.sort_values(by="in02a10", ascending=False).head(5)
    
    # Rename columns for clarity
    result.columns = ["state", "average_amount"]
    
    return result