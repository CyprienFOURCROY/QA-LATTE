import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    
    # Map state code to name
    state_map = {
        20: "Oaxaca"
    }
    
    # Filter for Oaxaca
    oaxaca_mask = df_portad["ent"] == 20.0
    
    # Filter for "Last 12 months money owed credit/loans" is "Value"
    # Based on metadata: crh02_1 means "Last 12 months money owed credit/loans"
    # Possible values: 1: Value, 2: Did not incur debts, 8: DK
    credit_value_mask = df_crh["crh02_1"] == 1.0
    
    # Join the two conditions
    combined_mask = oaxaca_mask & credit_value_mask
    
    # Get the folios that match
    matching_folios = df_portad.loc[combined_mask, "folio"].unique()
    
    # Calculate average age for these households
    avg_age = df_portad.loc[combined_mask, "edad"].mean()
    
    return pd.DataFrame({"average_age": [avg_age]})