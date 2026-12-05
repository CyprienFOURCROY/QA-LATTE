import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    
    # Filter households where "HHM owns living house?" is "No" (ah03a == 3)
    # Note: The sample shows 3.0 for 'No' and 1.0 for 'Yes'
    mask_no_house = df_ah['ah03a'] == 3.0
    
    # Merge with portad to get 'ent' (State) and 'edad' (Age)
    # We need to join on 'folio' and 'ls'
    merged = df_ah[mask_no_house].merge(
        df_portad[['folio', 'ls', 'ent']], 
        on=['folio', 'ls'], 
        how='inner'
    )
    
    # Filter for 'Value electronic device' (ah04e_2) > 500
    # The column ah04e_2 contains the value. We ignore missing values (NaN) naturally by using mean(skipna=True)
    # But first, we filter rows where the value is not NaN and > 500 to ensure we are only considering valid data points for the average calculation per state?
    # The question asks for the average of these households. Usually, this implies averaging the non-null values for that group.
    # However, if a household has a value > 500, it contributes. If it's NaN, it doesn't.
    # Let's calculate the mean of ah04e_2 for each state, skipping NaNs.
    
    # Group by State ('ent')
    grouped = merged.groupby('ent')['ah04e_2'].mean()
    
    # Filter groups where average > 500
    result = grouped[grouped > 500].sort_values(ascending=False)
    
    # Reset index to make 'ent' a column
    result = result.reset_index()
    result.columns = ['State', 'average_Value electronic device']
    
    return result