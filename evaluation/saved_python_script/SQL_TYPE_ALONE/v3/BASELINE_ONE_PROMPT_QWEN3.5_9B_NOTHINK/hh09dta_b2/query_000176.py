import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    
    # Map state codes to names
    state_map = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila',
        6: 'Colima', 7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato',
        12: 'Guerrero', 13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México', 16: 'Michoacán',
        17: 'Morelos', 18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca', 21: 'Puebla',
        22: 'Querétaro', 25: 'Sinaloa', 26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala',
        30: 'Veracruz', 31: 'Yucatán', 32: 'Zacatecas'
    }
    
    # Merge portad and crh on folio
    merged = df_portad.merge(df_crh, on='folio', how='inner')
    
    # Filter where crh04_1 is 1 (Value)
    # Note: The sample shows '1.0' as float, but metadata says '1: Value'. 
    # We assume 1 indicates 'Value'.
    filtered = merged[merged['crh04_1'] == 1.0]
    
    # Calculate average of crh04_2 (Value pesos total debts + interests) per state
    # Ignore missing values (NaN)
    avg_debt = filtered.groupby('ent')['crh04_2'].mean()
    
    # Filter states where average > 0
    valid_states = avg_debt[avg_debt > 0]
    
    # Sort by average descending and take top 10
    top_10 = valid_states.sort_values(ascending=False).head(10)
    
    # Prepare result dataframe
    result_data = []
    for state_code, avg_val in top_10.items():
        state_name = state_map.get(state_code, f"State_{state_code}")
        count = filtered[filtered['ent'] == state_code].shape[0]
        result_data.append({
            'State': state_name,
            'average_debt': avg_val,
            'num_households': count
        })
    
    result_df = pd.DataFrame(result_data)
    
    return result_df