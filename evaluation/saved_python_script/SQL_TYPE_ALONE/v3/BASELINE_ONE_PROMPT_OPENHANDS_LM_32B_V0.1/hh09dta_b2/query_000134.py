import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Filter households with "Value" in "Last 12 months money owed credit/loans"
    filtered_crh = df_crh[df_crh["crh02_1"] == 1]
    
    # Merge with portad to get state information
    merged_df = pd.merge(filtered_crh, df_portad, on="folio")
    
    # Replace NaN values in crh02_2 with 0
    merged_df["crh02_2"] = merged_df["crh02_2"].fillna(0)
    
    # Group by state and find the maximum debt value
    result = merged_df.groupby("ent")["crh02_2"].max().reset_index()
    
    # Sort by maximum debt value in descending order and get top 5
    result = result.sort_values(by="crh02_2", ascending=False).head(5)
    
    # Rename columns for clarity
    result.columns = ["state", "max_debt_value"]
    
    return result