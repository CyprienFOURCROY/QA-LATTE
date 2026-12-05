import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    
    # Filter for "Yes" (1) in natural disaster and "Value" (1) in credit/loans
    # Using .eq(1) to handle potential NaNs safely and match the "Yes"/"Value" criteria
    mask_disaster = df_crh['se01d'].eq(1)
    mask_credit = df_crh['crh02_1'].eq(1)
    
    # Merge the two conditions
    mask_combined = mask_disaster & mask_credit
    
    # Get the folios that match the criteria
    valid_folios = df_crh[mask_combined]['folio'].unique()
    
    # Filter the portad table to get ages for these households
    # Ensure we only include households where both conditions are met
    df_filtered = df_portad[df_portad['folio'].isin(valid_folios)]
    
    # Calculate average age and count
    avg_age = df_filtered['edad'].mean()
    count = len(df_filtered)
    
    return pd.DataFrame({
        "average_age": [avg_age],
        "number_of_households": [count]
    })