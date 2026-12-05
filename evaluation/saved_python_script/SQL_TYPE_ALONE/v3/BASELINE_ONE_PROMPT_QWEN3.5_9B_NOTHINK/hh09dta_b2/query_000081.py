import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    
    # Map state codes to names
    state_map = {
        2: "Baja California", 3: "Baja California Sur", 4: "Campeche", 5: "Coahuila",
        6: "Colima", 7: "Chiapas", 9: "Distrito Federal", 10: "Durango", 11: "Guanajuato",
        12: "Guerrero", 13: "Hidalgo", 14: "Jalisco", 15: "Estado de México", 16: "Michoacán",
        17: "Morelos", 18: "Nayarit", 19: "Nuevo León", 20: "Oaxaca", 21: "Puebla",
        22: "Querétaro", 25: "Sinaloa", 26: "Sonora", 28: "Tamaulipas", 29: "Tlaxcala",
        30: "Veracruz", 31: "Yucatán", 32: "Zacatecas"
    }
    
    # Filter households where "HHM owns living house?" is "No" (ah03a == 3)
    # We need to join on 'folio'
    df_filtered = df_ah[df_ah['ah03a'] == 3.0]
    
    # Merge with portad to get 'ent' (State) and 'edad' (Age)
    # Note: The sample shows 'ls' in portad is '02', '01', etc. and 'ls' in ah is float.
    # The join key is 'folio'.
    merged = df_filtered.merge(df_portad, on='folio', how='inner')
    
    # Map state code to name
    merged['State_Name'] = merged['ent'].map(state_map)
    
    # Group by State_Name and calculate average age and count
    grouped = merged.groupby('State_Name').agg(
        avg_age=('edad', 'mean'),
        count=('edad', 'count')
    ).reset_index()
    
    # Filter groups with at least 20 households
    filtered_groups = grouped[grouped['count'] >= 20]
    
    # Sort by average age descending and take top 5
    top_5 = filtered_groups.nlargest(5, 'avg_age')
    
    # Select columns and rename for output
    result = top_5[['State_Name', 'avg_age', 'count']].copy()
    result.columns = ['State', 'average_age', 'num_households']
    
    return result