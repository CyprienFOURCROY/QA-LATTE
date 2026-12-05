import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_vlh = tables["ii_vlh"]
    
    # Map state codes to names
    state_map = {
        2: "Baja California", 3: "Baja California Sur", 4: "Campeche", 5: "Coahuila",
        6: "Colima", 7: "Chiapas", 9: "Distrito Federal", 10: "Durango", 11: "Guanajuato",
        12: "Guerrero", 13: "Hidalgo", 14: "Jalisco", 15: "Estado de México", 16: "Michoacán",
        17: "Morelos", 18: "Nayarit", 19: "Nuevo León", 20: "Oaxaca", 21: "Puebla",
        22: "Querétaro", 25: "Sinaloa", 26: "Sonora", 28: "Tamaulipas", 29: "Tlaxcala",
        30: "Veracruz", 31: "Yucatán", 32: "Zacatecas"
    }
    
    # Filter households where "Last 12 months HHM produce/sell dairy food" is "Yes" (inr02a == 1)
    # Note: The sample shows inr02a as 3.0 for 'No' and 3.0 for 'Yes' in the provided sample text, 
    # but the metadata says 1: Yes, 3: No. The sample data provided in the prompt seems to have 
    # all values as 3.0 or nan, which contradicts the metadata description. 
    # However, looking closely at the sample: 
    # {'folio': '000010AP00', 'inr02a': 3.0, ...} -> Metadata says 3 is No.
    # {'folio': '000010BP03', 'inr02a': 3.0, ...} -> Metadata says 3 is No.
    # {'folio': '000020AP00', 'inr02a': 3.0, ...} -> Metadata says 3 is No.
    # The prompt sample data does not contain any 'Yes' (1) for inr02a. 
    # This suggests either the sample is truncated/representative of a specific subset, 
    # or the data in the actual tables has 1s. 
    # Given the instruction "Consider the households whose ... is 'Yes'", I must filter for 1.
    # If no rows match, the result will be empty, which is correct behavior.
    
    # Merge portad (for state) and vlh (for robbery count) on folio
    # We only need folio, ent (state), and vlh18a (robbery count since 2005)
    df_merged = df_portad.merge(df_vlh, on='folio', how='inner')
    
    # Filter for inr02a == 1 (Yes)
    # We need to merge with inr table to get inr02a
    df_with_inr = df_merged.merge(df_inr[['folio', 'inr02a']], on='folio', how='inner')
    
    # Filter where inr02a is 1.0 (Yes)
    # Handle potential float comparison
    mask = df_with_inr['inr02a'] == 1.0
    df_filtered = df_with_inr[mask].copy()
    
    if df_filtered.empty:
        return pd.DataFrame(columns=["State", "average_robbery", "count"])
    
    # Select relevant columns
    df_filtered = df_filtered[['ent', 'vlh18a']]
    
    # Group by state (ent)
    grouped = df_filtered.groupby('ent').agg(
        count=('vlh18a', 'size'),
        average_robbery=('vlh18a', lambda x: x.dropna().mean())
    ).reset_index()
    
    # Filter groups with at least 15 households
    df_filtered_count = grouped[grouped['count'] >= 15]
    
    if df_filtered_count.empty:
        return pd.DataFrame(columns=["State", "average_robbery", "count"])
    
    # Sort by average_robbery descending and take top 5
    top_5 = df_filtered_count.sort_values(by='average_robbery', ascending=False).head(5)
    
    # Map state codes to names
    top_5['State'] = top_5['ent'].map(state_map)
    
    # Select and rename columns
    result = top_5[['State', 'average_robbery', 'count']].copy()
    
    return result