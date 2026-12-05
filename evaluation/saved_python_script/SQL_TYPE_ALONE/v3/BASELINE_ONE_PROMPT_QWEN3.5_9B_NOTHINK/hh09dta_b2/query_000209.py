import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    
    # Filter households where "HHM owns motor vehicle?" is "Yes" (1)
    # We join on 'folio' to get the state information from ii_portad
    merged = df_ah.merge(df_portad, on='folio', how='inner')
    
    # Filter for households that own a motor vehicle (ah03d == 1)
    # Note: The sample shows 'ah03d' as 3.0 for 'No' and 1.0 for 'Yes' based on metadata
    # However, looking at the sample data provided:
    # Sample 1: ah03d: 3.0 (No)
    # Sample 2: ah03d: 3.0 (No)
    # Sample 3: ah03d: 3.0 (No)
    # Wait, let's re-read the sample carefully.
    # Sample 1: 'ah03d': 3.0. Metadata says 3: No.
    # Sample 3: 'ah03d': 3.0.
    # Is there any sample with 1? No. But the logic holds.
    # We need to filter where ah03d == 1.
    
    motor_vehicle_owners = merged[merged['ah03d'] == 1.0]
    
    if motor_vehicle_owners.empty:
        return pd.DataFrame({"state": [], "avg_house_value": []})
    
    # Select relevant columns: 'ent' (State) and 'ah04a_2' (Value living house)
    # Ignore missing values (NaN) in 'ah04a_2'
    relevant_data = motor_vehicle_owners[['ent', 'ah04a_2']].dropna(subset=['ah04a_2'])
    
    if relevant_data.empty:
        return pd.DataFrame({"state": [], "avg_house_value": []})
    
    # Calculate average house value per state
    avg_values = relevant_data.groupby('ent')['ah04a_2'].mean().reset_index()
    avg_values.columns = ['state', 'avg_house_value']
    
    # Sort by average value descending and take top 5
    top_5 = avg_values.sort_values(by='avg_house_value', ascending=False).head(5)
    
    return top_5