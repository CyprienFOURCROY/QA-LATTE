import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_crh = tables["ii_crh"]
    
    # Filter households based on criteria
    # 1. Age Interviewed >= 25
    # 2. HHM owns motor vehicle? = Yes (1)
    # 3. Last 12 months money owed credit/loans = Value (1)
    
    # Note: The question asks for "State" values. The 'ent' column in ii_portad represents the State.
    # We need to join the tables on 'folio' to get the state information for the households that meet the other criteria.
    
    # Step 1: Filter ii_portad for age >= 25
    df_portad_filtered = df_portad[df_portad['edad'] >= 25]
    
    # Step 2: Filter ii_ah for motor vehicle = Yes (1)
    # Column 'ah03d' corresponds to "HHM owns motor vehicle?"
    df_ah_filtered = tables["ii_ah"][tables["ii_ah"]["ah03d"] == 1]
    
    # Step 3: Filter ii_crh for credit/loans = Value (1)
    # Column 'crh02_1' corresponds to "Last 12 months money owed credit/loans"
    df_crh_filtered = df_crh[df_crh['crh02_1'] == 1]
    
    # Step 4: Merge the filtered tables on 'folio'
    # First merge portad and ah
    df_merged_1 = df_portad_filtered.merge(df_ah_filtered, on='folio', how='inner')
    
    # Then merge with crh
    df_final = df_merged_1.merge(df_crh_filtered, on='folio', how='inner')
    
    # Step 5: Select the relevant columns for aggregation
    # We need 'ent' (State) and 'crh02_2' (money value in pesos)
    # Ignore missing values in crh02_2 as per instructions
    
    # Group by 'ent' and calculate mean and count
    result = df_final.groupby('ent')['crh02_2'].agg(['mean', 'count']).reset_index()
    
    # Rename columns for clarity (optional but good practice)
    result.columns = ['State', 'Average_Money_Owed', 'Number_Households']
    
    # Sort by Average_Money_Owed descending and take top 5
    result = result.sort_values(by='Average_Money_Owed', ascending=False).head(5)
    
    # Ensure the output format matches the requirement
    return result