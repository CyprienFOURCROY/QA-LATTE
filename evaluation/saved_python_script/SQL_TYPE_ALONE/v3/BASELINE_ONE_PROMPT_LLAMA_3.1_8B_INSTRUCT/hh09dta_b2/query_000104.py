import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_portad = tables["ii_portad"]
    
    # Filter households whose "Last 12 months money owed credit/loans" is "Value"
    df_crh_value = df_crh[df_crh["crh02_1"] == 1]
    
    # Merge with ii_portad to get the number of interviewed persons
    df_crh_value = pd.merge(df_crh_value, df_portad, on="folio")
    
    # Group by household ID and count the number of interviewed persons
    df_crh_value = df_crh_value.groupby("folio").size().reset_index(name="count")
    
    # Filter households whose "Last 12 months money owed credit/loans" is "Value"
    df_crh_value = df_crh_value[df_crh_value["crh02_1"] == 1]
    
    # Group by household ID and get the maximum count
    max_count = df_crh_value.groupby("folio")["count"].max().reset_index()
    
    # Get the maximum count across all households
    max_count = max_count["count"].max()
    
    # Return the result as a one-row DataFrame
    return pd.DataFrame({"max_count": [max_count]})