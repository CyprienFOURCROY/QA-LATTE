import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households that have received pension
    pension_received = df_in[df_in["in01e_1"] == 1]
    
    # Merge with portad to get state information
    merged_df = pd.merge(pension_received, df_portad[["folio", "ent"]], on="folio")
    
    # Fill missing values in in01e_2 with 0
    merged_df["in01e_2"] = merged_df["in01e_2"].fillna(0)
    
    # Group by state and calculate the average pension received
    result = merged_df.groupby("ent")["in01e_2"].mean().reset_index()
    
    # Rename columns for clarity
    result.columns = ["state", "average_pension"]
    
    # Sort by average pension in descending order
    result = result.sort_values(by="average_pension", ascending=False).reset_index(drop=True)
    
    return result